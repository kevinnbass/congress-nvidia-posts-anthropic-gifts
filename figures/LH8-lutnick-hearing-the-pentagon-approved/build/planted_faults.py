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


def swap(path, old, new, count=1):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change: {old[:40]}"
    path.write_text(text.replace(old, new, count), encoding="utf-8")


def f_quote_word(d):      # a word of a quotation changed (the Secretary's row)
    swap(d / "build/quotes_spec.tsv", "They saw the license", "They saw the licenses")
    return True


def f_lead_title(d):      # "follow the lead of the Pentagon" put back into the headline (a word the sound does not settle)
    swap(d / "build/quotes_spec.tsv", "\tfor all four companies on the Pentagon's Chinese military list.\t", "\tfollow the lead of the Pentagon\t")
    swap(d / "build/make_record.py", "Commerce approved {N['chip']} licenses \\\"{Q0['C1']['title_piece']}\\\" ", "Commerce did not \\\"{Q0['C1']['title_piece']}\\\" on four Chinese companies. ")
    return True


def f_c1_whole(d):        # the whole of LH8-C1 put back into row 1
    swap(d / "build/quotes_spec.tsv", "\t[[you approved H200", "\tYet not only did your department not follow the lead of the Pentagon, but [[you approved H200")
    return True


def f_joined(d):          # two pieces the reading keeps apart, joined into one quotation
    swap(d / "LIMITS.md", 'which the president was" ... "positive for."', 'which the president was positive for."')
    return False


def f_lead_reason(d):     # a reason for keeping an unsettled word given again in the spec (no reason is accepted)
    t = (d / "build/quotes_spec.tsv").read_text(encoding="utf-8").split("\n")
    cells = t[1].split("\t"); cells[7] = "lead: 4 answers; the fifth (\"need\") is an answer whose clip starts on that word"
    t[1] = "\t".join(cells); (d / "build/quotes_spec.tsv").write_text("\n".join(t), encoding="utf-8")
    return True


def f_tick_state(d):      # a tick moved to State
    swap(d / "build/spec.json", '"mark": "disagreed"', '"mark": "approved"')
    return False


def f_number(d):          # the big number changed
    swap(d / "build/spec.json", '"number": "2 of 3"', '"number": "3 of 4"')
    return False


def f_commerce(d):        # Commerce added to the approving set
    swap(d / "build/make_record.py", "    approving = [d for d in four if d in {NAMES.get(x, x) for x in said}]", "    approving = [\"Commerce\"] + [d for d in four if d in {NAMES.get(x, x) for x in said}]")
    return True


def f_mapping(d):         # the row that holds War as the regulation's Defense taken away
    swap(d / "build/make_record.py", 'NAMES = {"War": "Defense"}', "NAMES = {}")
    return False


def f_regulation(d):      # a changed word in the regulation's sentence
    swap(d / "record/ecfr_750_3_20261201.txt", "have the authority to review any license application submitted", "have the authority to review some license application submitted")
    return False


def f_order_word(d):      # a word changed in the held text of Executive Order 14347 (Sec. 2(b))
    swap(d / "record/fr-2025-17508.txt", "may be referred to as the Department of War", "shall be referred to as the Department of War")
    return False


def f_war_basis(d):       # row M.war no longer rests on the order's Sec. 2(b)
    swap(d / "build/make_record.py", '(row E.2b; LIMITS.md, item {eo_item})', '(LIMITS.md, item {eo_item})')
    return True


def f_war_item(d):        # row M.war names an item of LIMITS.md that does not hold the order
    swap(d / "build/make_record.py", '(row E.2b; LIMITS.md, item {eo_item})', '(row E.2b; LIMITS.md, item {eo_item + 1})')
    return True


def f_head_removed(d):    # the head over the marks removed
    t = (d / "figure.html").read_text(encoding="utf-8")
    import re
    t2 = re.sub(r'<div class="fmhead">[^<]*</div>', "", t)
    assert t2 != t
    (d / "figure.html").write_text(t2, encoding="utf-8")
    return False


def f_row_heavy(d):       # one row's quotation drawn heavier
    swap(d / "figure.html", '<div class="said">', '<div class="said" style="font-weight:600">')
    return False


def f_key_repeated(d):    # a key of record.tsv repeated
    swap(d / "build/make_record.py", '("S.L6.before", "the line as heard, in two pieces"', '("S.L6", "the line as heard, in two pieces"')
    return True


def f_cell_word(d):       # a word changed inside a quotation of a cell of the reading
    swap(d / "record.tsv", '"uh" 2 (both open readings), nothing 2"', '"uh" 2 (both open readings), none 2"')
    return False


def f_crop_company(d):    # a changed company in the crop's passage
    swap(d / "record/crop.tsv", "43,000 for Baidu, and 4,000 for BYD.\t", "43,000 for Huawei, and 4,000 for BYD.\t")
    return False


def f_crop_first(d):      # the cut moved back to the disclosure's first paragraph (round 1's crop)
    swap(d / "build/make_pages.py", 'FIRST = ["BIS", "approved", "the", "export,"]', 'FIRST = ["companies", "identified", "as", "Chinese", "Military", "Companies"]')
    swap(d / "build/make_pages.py", 'MARKS = [["BIS", "approved"], ["Alibaba,"], ["Tencent"], ["Baidu,"], ["BYD."]]', 'MARKS = [["Department", "of", "War’s", "latest", "1260H", "list"], ["Alibaba"], ["Tencent"], ["Baidu,"], ["BYD."]]')
    subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_pages.py")], capture_output=True, text=True, check=True)
    return True


def f_limits_number(d):   # a figure of the disclosure changed in LIMITS.md
    swap(d / "LIMITS.md", "of 879,868 covered", "of 897,868 covered")
    return False


def f_limits_order(d):    # LIMITS.md's first two items in the other order
    t = (d / "LIMITS.md").read_text(encoding="utf-8")
    t = t.replace("\n1. The senator's facts stand", "\nX. The senator's facts stand").replace("\n2. That the Pentagon", "\n1. That the Pentagon").replace("\nX. The senator's facts stand", "\n2. The senator's facts stand")
    (d / "LIMITS.md").write_text(t, encoding="utf-8")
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
        fh.write("\nThe senator said so in her question.\n")
    return False


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery line was " + "verif" + "ied.\n")
    return False


def f_cspan(d):           # a file of the other caption track held
    (d / "record" / ("cs" + "pan_turns.txt")).write_text("[turn 1] WORDS\n", encoding="utf-8")
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_oath(d):            # a quoted line taken from before the oath
    swap(d / "build/quotes_spec.tsv", "LITERALLY SAW THE LICENSE AND APPROVED", "GOOD MORNING")
    return False


FAULTS = [("control: nothing planted", None, None),
          ("a word of a quotation changed", f_quote_word, "sound"),
          ("\"follow the lead of the Pentagon\" put back into the headline", f_lead_title, "sound"),
          ("the whole of LH8-C1 put back into row 1", f_c1_whole, "sound"),
          ("two pieces the reading keeps apart, joined", f_joined, "sound"),
          ("a reason for keeping an unsettled word given in the spec", f_lead_reason, "sound"),
          ("a tick moved to State", f_tick_state, "flow"),
          ("the big number changed to \"3 of 4\"", f_number, "numbers"),
          ("Commerce added to the approving set", f_commerce, "numbers"),
          ("the War = Defense row taken away", f_mapping, "numbers"),
          ("a changed word in the regulation's sentence", f_regulation, "passages"),
          ("a word changed in the order's held text (Sec. 2(b))", f_order_word, "passages"),
          ("row M.war no longer resting on row E.2b", f_war_basis, "numbers"),
          ("row M.war naming an item of LIMITS.md without the order", f_war_item, "record"),
          ("the head over the marks removed", f_head_removed, "marks"),
          ("one row's quotation drawn heavier", f_row_heavy, "marks"),
          ("a key of record.tsv repeated", f_key_repeated, "record"),
          ("a word changed inside a quotation of a reading's cell", f_cell_word, "record"),
          ("a changed company in the crop's passage", f_crop_company, "crop"),
          ("the cut moved back to the first paragraph", f_crop_first, "crop"),
          ("a figure of the disclosure changed in LIMITS.md", f_limits_number, "passages"),
          ("LIMITS.md's first two items swapped", f_limits_order, "passages"),
          ("the accent colour on a speaker's name", f_marks, "marks"),
          ("a picture too tall", f_shape, "shape"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a file of the other caption track held", f_cspan, "cspan"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("a quoted line from before the oath", f_oath, "card")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH8_planted_faults_", dir=a.scratch))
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
