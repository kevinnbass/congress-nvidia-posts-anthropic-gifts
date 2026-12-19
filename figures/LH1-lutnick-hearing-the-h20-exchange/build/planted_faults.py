#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER] [--cspan PATH/TO/cspan_transcript.json]

The copies are left in the scratch folder (default: the system's temporary folder). The entry itself is not changed.
With --cspan one more fault is planted: twenty words that stand in C-SPAN's captions alone, written into a copy's LIMITS.md.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new), encoding="utf-8")


def f_article(d, a):      # the caption track's word in place of the word heard
    for name in ("build/quotes_spec.tsv", "build/spec.json"):
        swap(d / name, "approved an H800 chip", "approved the H800 chip")
    return True


def f_unsettled(d, a):    # words the sound reading leaves unsettled, printed inside the quotation
    for name in ("build/quotes_spec.tsv", "build/spec.json"):
        swap(d / name, "Incredibly, the Biden administration approved an H800 chip", "without a license and unlimited sales")
    return True


def f_third(d, a):        # the chip's name written into a third senator's caption line
    swap(d / "record/committee_captions_lines.tsv", "SUCH A SWELL JOB OF ENFORCING", "SUCH A SWELL JOB OF ENFORCING THE H20")
    return False


def f_minute(d, a):       # an Eastern minute that does not hold
    swap(d / "build/spec.json", '"when": "10:22 AM Eastern"', '"when": "10:23 AM Eastern"')
    return False


def f_unstable(d, a):     # an Eastern minute on a row whose words can fall in either of two minutes
    swap(d / "build/spec.json", '"when": "21 minutes later"', '"when": "10:44 AM Eastern"')
    return False


def f_later(d, a):        # a distance from the answer that is not the measured one
    swap(d / "build/spec.json", '"when": "21 minutes later"', '"when": "22 minutes later"')
    return False


def f_count(d, a):        # a count on the card that is not the count of record.tsv
    swap(d / "build/spec.json", "Senators who named the H20: 2 of the committee's 24.", "Senators who named the H20: 0 of the committee's 24.")
    return False


def f_witness(d, a):      # the accent colour on a senator's name as well
    swap(d / "build/spec.json", '"who": "Chairman Tim Scott (R-S.C.)",', '"who": "Chairman Tim Scott (R-S.C.)", "witness": true,')
    return False


def f_cspan_words(d, a):  # caption words in a C-SPAN table
    p = d / "record/cspan_h20_named.tsv"
    rows = p.read_text(encoding="utf-8").splitlines()
    rows[0] += "\twords_around"
    rows[1:] = [r + "\tWORDS OF THE BROADCASTER'S CAPTIONS WOULD STAND HERE" for r in rows[1:]]
    p.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return False


def f_path(d, a):         # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_cspan_run(d, a):    # twenty words that stand in C-SPAN's captions alone
    norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()
    cw = norm(" ".join(p.get("text") or "" for p in json.loads(Path(a.cspan).read_text())["parts"])).split()
    own = " " + norm(" ".join(l.split("\t")[-1] for l in (d / "record/committee_captions_lines.tsv").read_text(encoding="utf-8").splitlines())) + " "
    for i in range(0, len(cw) - 20, 7):
        run = cw[i:i + 20]
        if all(" " + " ".join(run[j:j + 7]) + " " not in own for j in range(14)):
            break
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\n" + " ".join(run).lower() + "\n")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("the caption track's article in a quotation", f_article, "sound"),
          ("unsettled words inside a quotation", f_unsettled, "sound"),
          ("the H20 written into a third senator's line", f_third, "recount"),
          ("a wrong Eastern minute beside a row", f_minute, "times"),
          ("an Eastern minute where the words can fall in two minutes", f_unstable, "times"),
          ("a wrong distance from the answer", f_later, "times"),
          ("another count on the card", f_count, "recount"),
          ("the accent colour on a senator's name", f_witness, "marks"),
          ("caption words in a C-SPAN table", f_cspan_words, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    ap.add_argument("--cspan")
    a = ap.parse_args()
    faults = FAULTS + ([("twenty words of C-SPAN's captions in LIMITS.md", f_cspan_run, "cspan")] if a.cspan else [])
    root = Path(tempfile.mkdtemp(prefix="LH1_planted_faults_", dir=a.scratch))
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
