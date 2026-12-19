#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER] [--cspan PATH/TO/cspan_transcript.json]

The copies are left in the scratch folder (default: the system's temporary folder). The entry itself is not changed.
With --cspan one more fault is planted: twenty words that stand in C-SPAN's captions alone, written into a copy's LIMITS.md.
"""
import argparse, importlib.util, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new), encoding="utf-8")


def f_number(d, a):       # a big number that is not the report's
    swap(d / "build/spec.json", '"number": "$324 million"', '"number": "$342 million"')
    return False


def f_bar_value(d, a):    # a bar's value that is not the report's
    swap(d / "build/spec.json", '"a_value": 112', '"a_value": 62')
    return False


def f_bar_drawn(d, a):    # a bar drawn longer than its value
    page = (d / "figure.html").read_text(encoding="utf-8")
    m = re.search(r'(class="bar a" data-value="16" style="width:)([\d.]+)(%")', page)
    assert m
    (d / "figure.html").write_text(page.replace(m.group(0), m.group(1) + "44.0" + m.group(3)), encoding="utf-8")
    return False


def f_caption_word(d, a): # the caption track's words in place of the words heard
    swap(d / "build/quotes_spec.tsv", "and he refused to enforce our export control laws |", "and refused to enforce our export control laws |")
    swap(d / "build/spec.json", "[[and he refused to enforce our export control laws]]", "[[and refused to enforce our export control laws]]")
    return True


def f_unsettled(d, a):    # words the sound reading leaves unsettled, printed inside the quotation
    swap(d / "build/quotes_spec.tsv", "and he refused to enforce our export control laws |", "and he refused to enforce our export control laws to crack down on chips smuggling |")
    swap(d / "build/spec.json", "[[and he refused to enforce our export control laws]]", "[[and he refused to enforce our export control laws to crack down on chips smuggling]]")
    return True


def f_report(d, a):       # the report's sentence changed in the held text
    swap(d / "record/fy2025-bis-annual-report.txt", "This is an 18-fold increase", "This is an 8-fold increase")
    return False


def f_crop(d, a):         # other words under the crop's highlight
    swap(d / "record/crop.tsv", "This is an 18-fold increase", "This is a 28-fold increase")
    return False


def f_said(d, a):         # one of the figures written into a senator's caption line
    swap(d / "record/committee_captions_lines.tsv", "SUCH A SWELL JOB OF ENFORCING", "SUCH A SWELL JOB OF ENFORCING WITH 324 MILLION")
    return False


def f_pronoun(d, a):      # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe Secretary said so in his opening.\n")
    return False


def f_cspan_words(d, a):  # caption words in the C-SPAN table
    with (d / "record/cspan_checks.tsv").open("a", encoding="utf-8") as fh:
        fh.write("words\tWORDS OF THE BROADCASTER'S CAPTIONS WOULD STAND HERE\twords\n")
    return False


def f_path(d, a):         # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_cspan_run(d, a):    # twenty words that stand in C-SPAN's captions alone
    sp = importlib.util.spec_from_file_location("ck", d / "build" / "check.py"); ck = importlib.util.module_from_spec(sp); sp.loader.exec_module(ck)
    cw = ck.norm(" ".join(p.get("text") or "" for p in json.loads(Path(a.cspan).read_text())["parts"])).split()
    own = ck.own_words()
    owng = {tuple(own[i:i + 7]) for i in range(len(own) - 6)}
    for i in range(0, len(cw) - 20, 7):
        run = cw[i:i + 20]
        if all(tuple(run[j:j + 7]) not in owng for j in range(14)):
            break
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\n" + " ".join(run).lower() + "\n")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a big number that is not the report's", f_number, "numbers"),
          ("a bar's value that is not the report's", f_bar_value, "numbers"),
          ("a bar drawn longer than its value", f_bar_drawn, "bars"),
          ("the caption track's words in the quotation", f_caption_word, "sound"),
          ("unsettled words inside the quotation", f_unsettled, "sound"),
          ("the report's sentence changed in the held text", f_report, "numbers"),
          ("other words under the crop's highlight", f_crop, "crop"),
          ("a figure written into a senator's caption line", f_said, "said"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("caption words in the C-SPAN table", f_cspan_words, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    ap.add_argument("--cspan")
    a = ap.parse_args()
    faults = FAULTS + ([("twenty words of C-SPAN's captions in LIMITS.md", f_cspan_run, "cspan")] if a.cspan else [])
    root = Path(tempfile.mkdtemp(prefix="LH2_planted_faults_", dir=a.scratch))
    extra = ["--cspan", a.cspan] if a.cspan else []
    missed = 0
    for i, (what, plant, expect) in enumerate(faults):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        if plant and plant(d, a):
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")] + extra, capture_output=True, text=True).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(faults) - 1} faults and a control; copies in {root})")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
