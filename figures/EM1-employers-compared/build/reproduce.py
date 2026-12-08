#!/usr/bin/env python3
"""Rebuilds this entry from the repository's tables into a new folder and compares the result with the entry's own files.

Steps: build/figdata.py (the numbers, with its four controls) -> build/limits_facts.py (the figures LIMITS.md states beyond the
pictures) -> build/build_figs.py (the nine pages and elements.tsv) -> build/check.py (a second count of what the pages print) ->
the comparison: data.json, top_five_by_recipient.tsv, limits_facts.tsv, elements.tsv and the nine pages must equal the entry's
files byte for byte. With --render the pages are also rendered (build/render.py, which needs
Playwright and a Chromium browser) and the nine pictures compared with the entry's byte for byte; a picture rendered with another
browser build can differ in its bytes and still be the same picture. With --self-test three numbers of a copy of elements.tsv are
changed, one at a time, and build/check.py must refuse each copy.

Usage: python3 -I -B build/reproduce.py --out DIR [--root DIR] [--render --chrome PATH] [--self-test]
--out must not exist. --root is the repository's root (default: the folder two levels above this entry's folder, which is the
root when the entry stands at figures/<its name>/). Nothing in the entry is changed.
Prints one line per comparison and REPRODUCED or NOT REPRODUCED last; exit 0 only on REPRODUCED."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE.parent
PAGES = ["EM1-employers-ranked", "EM2-givers", "EM3-gift-size", "EM4-party", "EM5-months", "EM6-members-by-level", "EM7-top-five",
         "EM8-committees", "EM9-anthropic-givers"]
FAULTS = [("EM5-months", "peak.label", "$2,332,610", "$2,332,611"), ("EM9-anthropic-givers", "h1.black", "35 givers", "36 givers"),
          ("EM8-committees", "row1.four", "$311,150", "$311,151")]


def run(label, cmd, expect=0, last_line=None):
    r = subprocess.run(cmd, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    ok = r.returncode == expect and (last_line is None or last == last_line)   # a script that crashed prints no last line of its own
    print(f"{'OK  ' if ok else 'FAIL'} {label}: exit {r.returncode}{'' if expect == 0 else f' (must be {expect})'} | {last[:150]}")
    if not ok:
        print(r.stderr[-800:])
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=str(HERE.parents[2]))
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--chrome", default=None)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    out, root = Path(a.out), Path(a.root)
    if out.exists():
        sys.exit(f"exists: {out}")
    out.mkdir(parents=True)
    py = [sys.executable, "-I", "-B"]
    good = run("the numbers (build/figdata.py)", py + [str(HERE / "figdata.py"), str(root), str(out / "data")])
    good = good and run("the figures of LIMITS.md (build/limits_facts.py)", py + [str(HERE / "limits_facts.py"), str(root), str(out / "data")])
    good = good and run("the pages (build/build_figs.py)", py + [str(HERE / "build_figs.py"), str(out / "data/data.json"), str(HERE / "fonts"), str(out / "pages")])
    good = good and run("the second count (build/check.py)", py + [str(HERE / "check.py"), str(root), str(out / "pages/elements.tsv")])
    if not good:
        print("NOT REPRODUCED")
        return 1
    pairs = [(out / "data/data.json", ENTRY / "record/data.json"), (out / "data/top_five_by_recipient.tsv", ENTRY / "record/top_five_by_recipient.tsv"),
             (out / "data/limits_facts.tsv", ENTRY / "record/limits_facts.tsv"),
             (out / "pages/elements.tsv", ENTRY / "elements.tsv")] + [(out / f"pages/{p}.html", ENTRY / f"{p}.html") for p in PAGES]
    if a.render:
        if not a.chrome:
            sys.exit("--render needs --chrome PATH")
        good = run("the pictures (build/render.py)", py + [str(HERE / "render.py"), str(out / "pages"), a.chrome]) and good
        pairs += [(out / f"pages/{p}.png", ENTRY / f"{p}.png") for p in PAGES]
    for new, old in pairs:
        same = new.is_file() and old.is_file() and new.read_bytes() == old.read_bytes()
        print(f"{'OK  ' if same else 'DIFF'} {old.relative_to(ENTRY)} equals the rebuilt file")
        good = good and same
    if a.self_test:
        text = (ENTRY / "elements.tsv").read_text(encoding="utf-8")
        for i, (fig, el, old, new) in enumerate(FAULTS, 1):
            line = next(l for l in text.splitlines() if l.startswith(f"{fig}\t{el}\t"))
            assert old in line, (fig, el, old)
            f = out / f"fault{i}.elements.tsv"
            f.write_text(text.replace(line, line.replace(old, new)), encoding="utf-8")
            good = run(f"self-test {i}: {fig} {el} with {old} changed to {new} is refused", py + [str(HERE / "check.py"), str(root), str(f)], expect=1, last_line="CHECK FAILED") and good
    print("REPRODUCED" if good else "NOT REPRODUCED")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
