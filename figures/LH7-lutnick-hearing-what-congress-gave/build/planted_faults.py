#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

The copies' checks run with the caller's environment. Faults that change a spec make the tables (and, where marked,
the card) again in the copy, as a builder would; drawing the card needs headless Google Chrome (and HOME, CARD_SCRATCH
set to writable folders where the home folder is not). The copies are left in the scratch folder (default: the system's
temporary folder). The entry itself is not changed.
"""
import argparse, json, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new, count=-1):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new, count), encoding="utf-8")


def f_b26(d):             # the fiscal 2026 request changed in its held text
    swap(d / "record/BUDGET-2026-APP-2-6.txt", "$303,000,000,", "$330,000,000,")
    return False


def f_law(d):             # the enacted sum changed in the held text of the law
    swap(d / "record/PLAW-119publ74.txt", "$235,000,000,", "$253,000,000,")
    return False


def f_b27(d):             # the fiscal 2027 request changed in its held text
    swap(d / "record/BUDGET-2027-APP-2-6.txt", "$450,000,000,", "$405,000,000,")
    return False


def f_kessler(d):         # the enforcement unit's figure changed in the held testimony
    swap(d / "record/HHRG-119-FA00-Wstate-KesslerJ-20260714.txt", "$122", "$112")
    return False


def f_number(d):          # a big number that is not the request less the enacted sum
    swap(d / "build/spec.json", '"number": "$68 million"', '"number": "$86 million"')
    return False


def f_bar(d):             # a bar drawn to another figure
    s = json.loads((d / "build/spec.json").read_text())
    s["bars"]["items"][0]["value"] = 350
    (d / "build/spec.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
    return "card"


def f_bar_png(d):         # the picture's enacted bar painted longer than its figure
    from PIL import Image, ImageDraw
    rows = [l.split("\t") for l in (d / "record/bars_drawn.tsv").read_text().splitlines()[1:]]
    left, y, track, w = (float(x) for x in rows[1][1:5])
    img = Image.open(d / "figure.png").convert("RGB")
    colour = img.getpixel((int(left) + 3, round(y)))
    ImageDraw.Draw(img).rectangle([int(left), round(y) - 5, int(left + w) + 40, round(y) + 5], fill=colour)
    img.save(d / "figure.png")
    return False


def f_highlight_row(d):   # a changed word in the highlighted passage of the Secretary's row
    swap(d / "build/quotes_spec.tsv", "[[And you have given me $235 million to run the enforcement and licensing", "[[And you have given me $235 million to run the enforcement and the licensing")
    return "card"


def f_highlight_crop(d):  # a changed amount under a crop's highlight
    swap(d / "record/crops.tsv", "$235,000,000,\n", "$253,000,000,\n")
    return False


def f_continued(d):       # a quoted "I have continued" (the captions' words; the sound leaves "I continue" or "I've continued")
    swap(d / "build/quotes_spec.tsv", "I think it should be 10 times larger.\"", "I think it should be 10 times larger. I have continued to ask for more money.\"")
    return "card"


def f_unsettled(d):       # a word the sound leaves unsettled ("spent") printed in the Secretary's row
    swap(d / "build/quotes_spec.tsv", "\"290 people, that's what we have in the enforcement police\"", "\"290 people, that's what we have in the enforcement police, right? We spent\"")
    return "card"


def f_joined(d):          # the two pieces of the Secretary's row joined as one quotation
    swap(d / "build/quotes_spec.tsv", "enforcement police\" ... \"[[And you", "enforcement police [[And you")
    return "card"


def f_caption_word(d):    # a word only the committee's captions carry, in a quotation of LIMITS ("I have sought")
    swap(d / "build/quotes_spec.tsv", "I've sought to double their budget, to have more officers", "I have sought to double their budget, to have more officers")
    return "tables"


def f_k25(d):             # a changed figure in the testimony of June 12, 2025
    swap(d / "record/HHRG-119-FA19-Wstate-KesslerJ-20250612-U1.txt", "$303 million for BIS", "$330 million for BIS")
    return False


def f_k25_name(d):        # the testimony's name line not its own (a committee it does not name)
    swap(d / "build/spec.json", "written testimony to the House South and Central Asia Subcommittee", "written testimony to the House Foreign Affairs Committee")
    return "card"


def f_negatives(d):       # the control of the negative count finds nothing (ENTITY and ENTITIES taken out of the captions)
    path = d / "record/committee_captions_lines.tsv"
    path.write_text(path.read_text(encoding="utf-8").replace("ENTITIES", "AGENCIES").replace("ENTITY", "AGENCY"), encoding="utf-8")
    return "tables"


def f_member(d):          # the money row changed
    swap(d / "record/member_money_cramer.tsv", "\t57000.00\t", "\t75000.00\t")
    return False


def f_security_named(d):  # a senator named in the item on the security detail
    swap(d / "LIMITS.md", "At the same hearing a senator asked", "At the same hearing Senator Warner asked")
    return False


def f_bh2(d):             # the sentence of BH2 not letter for letter
    swap(d / "claims.tsv", "money from Anthropic’s side.", "money from Anthropic's side.")
    return False


def f_quoted_word(d):     # a quoted word that is not in the reading
    swap(d / "build/quotes_spec.tsv", "I think it should be 10 times larger.", "I think it should be ten times larger.")
    return "card"


def f_kessler_row(d):     # the Under Secretary's row not word for word the testimony
    swap(d / "build/spec.json", "builds on these tremendous accomplishments by requesting", "builds on these accomplishments by requesting")
    return "card"


def f_no_oath(d):         # the swearing-in taken out of the captions: "under oath" stands on nothing
    swap(d / "record/committee_captions_lines.tsv", "SWEAR YOU IN?", "SEE YOU IN?")
    return False


def f_marks(d):           # the accent colour on a requested bar
    s = json.loads((d / "build/spec.json").read_text())
    s["bars"]["items"][0]["accent"] = True
    (d / "build/spec.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
    return "card"


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_limits(d):          # a figure in LIMITS.md that no row holds
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\n12. The Bureau also had $777,000,000 from elsewhere.\n")
    return False


def f_limits_quote(d):    # a quotation in LIMITS.md that no held text carries
    swap(d / "LIMITS.md", "\"10 times larger\" is the Secretary's opinion", "\"20 times larger\" is the Secretary's opinion")
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nThe Secretary said so in his answer.\n")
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
          ("the fiscal 2026 request changed in its held text", f_b26, "numbers"),
          ("the enacted sum changed in the held text of the law", f_law, "numbers"),
          ("the fiscal 2027 request changed in its held text", f_b27, "numbers"),
          ("the enforcement unit's figure changed in the held testimony", f_kessler, "numbers"),
          ("a big number that is not the request less the enacted sum", f_number, "numbers"),
          ("a bar drawn to another figure", f_bar, "bars"),
          ("the picture's enacted bar painted longer than its figure", f_bar_png, "bars"),
          ("a changed word in the highlighted passage of the Secretary's row", f_highlight_row, "sound"),
          ("a changed amount under a crop's highlight", f_highlight_crop, "crop"),
          ("a quoted word that is not in the reading", f_quoted_word, "sound"),
          ("a quoted \"I have continued\" (not in the reading)", f_continued, "sound"),
          ("a word the sound leaves unsettled (\"spent\") in the Secretary's row", f_unsettled, "sound"),
          ("the two pieces of the Secretary's row joined as one quotation", f_joined, "sound"),
          ("a word only the captions carry (\"I have sought\") quoted in LIMITS", f_caption_word, "sound"),
          ("a changed figure in the testimony of June 12, 2025", f_k25, "numbers"),
          ("the testimony's name line not its own", f_k25_name, "passages"),
          ("the negatives' control finds nothing", f_negatives, "negatives"),
          ("the money row changed", f_member, "member"),
          ("a senator named in the item on the security detail", f_security_named, "captions"),
          ("the sentence of BH2 not letter for letter", f_bh2, "claims"),
          ("the Under Secretary's row not word for word the testimony", f_kessler_row, "passages"),
          ("the swearing-in taken out of the captions", f_no_oath, "card"),
          ("the accent colour on a requested bar", f_marks, "marks"),
          ("a picture too tall", f_shape, "shape"),
          ("a figure in LIMITS.md that no row holds", f_limits, "numbers"),
          ("a quotation in LIMITS.md that no held text carries", f_limits_quote, "passages"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a file of the broadcaster's captions held", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH7_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        env = dict(os.environ)
        if redo:
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
            if redo == "card":
                subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "build_card.py"), str(d / "build" / "spec.json"), str(d / "figure")], capture_output=True, text=True, cwd=d)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True, env=env).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control; copies in {root.name})")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
