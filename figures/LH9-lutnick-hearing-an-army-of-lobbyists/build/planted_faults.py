#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

Faults that change a spec or a builder make the tables (and, where marked, the card) again in the copy, as a builder would;
drawing the card needs headless Google Chrome (and HOME, CARD_SCRATCH set to writable folders where the home folder is not).
The copies are left in the scratch folder (default: the system's temporary folder). The entry itself is not changed.
"""
import argparse, json, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new, count=-1):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new, count), encoding="utf-8")


def spec_edit(d, fn):
    s = json.loads((d / "build/spec.json").read_text())
    fn(s)
    (d / "build/spec.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")


def f_word(d):            # a word changed in the quoted line
    swap(d / "build/quotes_spec.tsv", "[[an army of lobbyists on Capitol Hill]]", "[[an army of lobbyists in Capitol Hill]]")
    return "card"


def f_panel_figure(d):    # a figure of the panel changed on the page
    swap(d / "figure.html", "$3,500", "$3,900")
    return False


def f_held_table(d):      # a held table changed
    swap(d / "record/money_banks.tsv", "\t67000.00\t", "\t76000.00\t")
    return False


def f_scale(d):           # a bar not to scale: Anthropic's lobbyists' bar painted longer in the picture
    from PIL import Image, ImageDraw
    rows = [l.split("\t") for l in (d / "record/bars_drawn.tsv").read_text().splitlines()[1:]]
    r = next(x for x in rows if x[0] == "lob" and x[1] == "Anthropic")
    left, y, w = float(r[3]), round(float(r[4])), float(r[6])
    img = Image.open(d / "figure.png").convert("RGB")
    colour = img.getpixel((int(left) + 3, y))
    ImageDraw.Draw(img).rectangle([int(left), y - 5, int(left + w) + 60, y + 5], fill=colour)
    img.save(d / "figure.png")
    return False


def f_zero_bar(d):        # a zero drawn with a bar (the builder draws every bar, at least 2 percent long)
    swap(d / "build/build_card.py", 'style="width:{100 * b["value"] / top:.4f}%"></span>\') if b["value"] else ""',
         'style="width:{max(2, 100 * b["value"] / top):.4f}%"></span>\') if True else ""')
    return "card"


def f_one_company(d):     # the lobbyists' line drawn for one company alone
    spec_edit(d, lambda s: s["pairs"]["lines"][2].__setitem__("bars", s["pairs"]["lines"][2]["bars"][:1]))
    return "card"


def f_summed(d):          # the three lines summed on the card
    spec_edit(d, lambda s: s.__setitem__("note", s["note"] + " Anthropic's side, the three lines: $77,000."))
    return "card"


def f_readme_size(d):     # README gives a size the picture does not have
    swap(d / "README.md", "(3000 by 3703 pixels)", "(3000 by 3702 pixels)")
    return "shape"


def f_big(d):             # the big number changed
    spec_edit(d, lambda s: s.__setitem__("number", "$76,000 to {NV.emp}"))
    return "card"


def f_bills(d):           # the words "Anthropic's bills" on the card
    spec_edit(d, lambda s: s["pairs"].__setitem__("head", s["pairs"]["head"] + ", on Anthropic's bills"))
    return "card"


def f_limits_swap(d):     # two items of LIMITS swapped
    t = (d / "LIMITS.md").read_text(encoding="utf-8").split("\n")
    i2 = next(i for i, l in enumerate(t) if l.startswith("2. ")); i3 = next(i for i, l in enumerate(t) if l.startswith("3. "))
    t[i2], t[i3] = "2. " + t[i3][3:], "3. " + t[i2][3:]
    (d / "LIMITS.md").write_text("\n".join(t), encoding="utf-8")
    return False


def f_pronoun(d):         # a pronoun for a named person
    with (d / "LIMITS.md").open("a", encoding="utf-8") as fh:
        fh.write("\nSenator Banks said so in his own words.\n")
    return False


def f_unsettled(d):       # the unsettled word "money" printed after LH9-B3
    swap(d / "LIMITS.md", "all over the place to spend lots of\"", "all over the place to spend lots of money\"")
    return False


def f_joined(d):          # LH9-B2b and LH9-B2c joined as one quotation
    swap(d / "LIMITS.md", "\"who opposes\" and \"important legislation", "\"who opposes important legislation")
    return False


def f_bill_count(d):      # a count of LIMITS item 1 not the held table's
    swap(d / "LIMITS.md", "(S. 1705), 5 and 12", "(S. 1705), 5 and 2")
    return False


def f_title(d):           # a short title changed in the held cut of the bills table
    swap(d / "record/bills_named.tsv", "S. 4456\tAI OVERWATCH Act\t", "S. 4456\tAI OVERSIGHT Act\t")
    return False


def f_pair_swap(d):       # a count paired with the wrong bill: the pairs of S. 4281 and S. 4456 swapped in LIMITS item 1
    swap(d / "LIMITS.md", "(S. 4281), 5 and 0", "(S. 4281), @@")
    swap(d / "LIMITS.md", "(S. 4456), 8 and 6", "(S. 4456), 5 and 0")
    swap(d / "LIMITS.md", "(S. 4281), @@", "(S. 4281), 8 and 6")
    return False


def f_title_swap(d):      # a title set beside the wrong bill number in LIMITS item 1
    swap(d / "LIMITS.md", "the Chip Security Act (S. 1705)", "the BLADE Act (S. 1705)")
    return False


def f_sponsor(d):         # the senator given as sponsor of a bill whose sponsor_id is not the member row's
    swap(d / "build/make_limits.py", 'sponsor = ("The member row held here', 'sponsor = ("For the Chip Security Act (S. 1705) the table gives the senator as its sponsor. The member row held here')
    return "limits"


def f_text_pronoun(d):    # a pronoun for the senator in a TEXT row of claims.tsv
    swap(d / "build/make_record.py", '"Senator Banks, questioning the Secretary of Commerce', '"He, questioning the Secretary of Commerce')
    return "record"


def f_text_joined(d):     # LH9-B2b and LH9-B2c joined as one quotation in the TEXT row T3
    swap(d / "build/make_record.py", r"""}\" (row S.B2b) and \"{""", "} {")
    return "record"


def f_kept_word(d):       # a word the repository keeps out
    with (d / "README.md").open("a", encoding="utf-8") as fh:
        fh.write("\nEvery figure was " + "verif" + "ied.\n")
    return False


def f_shape(d):           # a picture too tall
    b = bytearray((d / "figure.png").read_bytes())
    b[20:24] = struct.pack(">I", 3900)
    (d / "figure.png").write_bytes(bytes(b))
    return False


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/build_card.py", 'dir=os.environ.get("CARD_SCRATCH") or None', 'dir="' + "/" + 'mnt/work/scratch"')
    return False


def f_first_filed_label(d):   # "as first filed" taken out of the big number's label
    spec_edit(d, lambda s: s.__setitem__("number_label", s["number_label"].replace("reports as first filed, received", "reports received")))
    return "card"


def f_amended_employer(d):    # a line's amended employer changed in the held table of the twelve lines
    swap(d / "record/banks_lines_read.tsv", "\tINFORMATION REQUESTED\t", "\tANTHROPIC\t", 1)
    return False


def f_newest_table(d):        # the 10,500.00 changed in the held split
    swap(d / "record/banks_lines_by_rule.tsv", "\t3\t10500.00", "\t3\t10800.00")
    return False


def f_newest_limits(d):       # the 10,500.00 changed in LIMITS item 1
    swap(d / "LIMITS.md", "$10,500.00", "$10,800.00")
    return False


def f_item1_moved(d):         # LIMITS item 1 moved below the lobbying item
    t = (d / "LIMITS.md").read_text(encoding="utf-8").split("\n")
    i1 = next(i for i, l in enumerate(t) if l.startswith("1. ")); i2 = next(i for i, l in enumerate(t) if l.startswith("2. "))
    t[i1], t[i2] = "1. " + t[i2][3:], "2. " + t[i1][3:]
    (d / "LIMITS.md").write_text("\n".join(t), encoding="utf-8")
    return False


def f_doubled(d):         # clean() leaves the article before the name it swaps: the article given twice again
    swap(d / "build/make_record.py", """lambda m: (m.group(1) or "the ") + "other caption track's " + m.group(2) + "line\"""",
         """lambda m: (m.group(1) or "") + "the other caption track's " + m.group(2) + "line\"""")
    return "record"


def f_paid(d):            # "paid" in the entry's own words of a TEXT row
    swap(d / "build/make_record.py", "Anthropic's PAC gave Senator Banks's committees", "Anthropic's PAC paid Senator Banks's committees")
    return "record"


def f_67000_bare(d):      # 67,000 printed in a row with no "first reported", "as first filed" or 10,500
    swap(d / "build/make_record.py", "what Senator Banks said about lobbyists at the Lutnick hearing.\"", "what Senator Banks said about lobbyists at the Lutnick hearing, beside the 67,000 dollars.\"")
    return "record"


def f_donors(d):          # "Anthropic donors" in LIMITS.md's own words
    swap(d / "build/LIMITS.template.md", "T11 to T13 are questions of the texts.", "T11 to T13 are questions of the texts about Anthropic donors.")
    return "limits"


def f_bk1_gone(d):        # the sentence that names the published entry BK1 taken out of LIMITS item 1
    swap(d / "build/LIMITS.template.md", " Every one of the lines as first filed and as amended is published in this repository's entry `figures/BK1-banks-amended-reports` (pushed Dec. 9, 2026; source S14), in its `record/lines_first_filed_and_amended.tsv`: read the lines there.", "")
    return "limits"


def f_bk1_commit(d):      # the BK1 row of sources.tsv given another commit
    swap(d / "sources.tsv", "aa56e60d54451ef6ef0b6ad5c1c9c6b6efa47296/figures", "aa56e60d54451ef6ef0b6ad5c1c9c6b6efa47297/figures")
    return False


def f_item7_captions(d):  # LIMITS item 7 labels the sound reading's quotation as the committee captions again
    swap(d / "build/LIMITS.template.md", "(as heard, in a later turn):", "(committee captions, a later turn of the senator):")
    return "limits"


def f_vf_share(d):        # a share changed in the held table of the Banks Victory Fund (the leadership PAC's 8,000.00 made 9,000.00)
    swap(d / "record/banks_victory_fund_shares.tsv", "\t3\t8000.00\t", "\t3\t9000.00\t")
    return False


def f_vf_limits(d):       # the 22,000.00 changed in LIMITS item 5
    swap(d / "LIMITS.md", "$22,000.00 of it reached", "$23,000.00 of it reached")
    return False


def f_vf_gone(d):         # the sentence on the Banks Victory Fund taken out of LIMITS item 5
    t = (d / "build/LIMITS.template.md").read_text(encoding="utf-8")
    i = t.index(" Of the {FF.first}, {JFC.all} are"); j = t.index(" A zero means")
    (d / "build/LIMITS.template.md").write_text(t[:i] + t[j:], encoding="utf-8")
    return "limits"


def f_old_title(d):       # the old accent sentence of the title put back (no "first reported")
    spec_edit(d, lambda s: s["headline"][1].__setitem__(0, "Gifts to Sen. Banks from people who name Anthropic as their employer: {A.emp}. From people who name Nvidia: {NV.emp}."))
    return "card"


def f_note_item(d):       # a wrong item number typed for the row note of elements.tsv
    swap(d / "build/make_record.py", 'f"LIMITS.md item {limits_item(NOTE_RESTS_ON)}"', '"LIMITS.md item 3"')
    return True


FAULTS = [("control: nothing planted", None, None),
          ("a word changed in the quoted line", f_word, "sound"),
          ("a figure of the panel changed on the page", f_panel_figure, "figure"),
          ("a held table changed", f_held_table, "inputs"),
          ("a bar not to scale", f_scale, "bars"),
          ("a zero drawn with a bar", f_zero_bar, "bars"),
          ("the lobbyists' line drawn for one company", f_one_company, "bars"),
          ("the three lines summed on the card", f_summed, "numbers"),
          ("the big number changed", f_big, "numbers"),
          ("the words \"Anthropic's bills\" on the card", f_bills, "words"),
          ("two LIMITS items swapped", f_limits_swap, "limits"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("the unsettled word after LH9-B3 quoted", f_unsettled, "sound"),
          ("LH9-B2b and LH9-B2c joined", f_joined, "sound"),
          ("a bill count of LIMITS not the table's", f_bill_count, "limits"),
          ("a short title changed in the held cut of the bills table", f_title, "inputs"),
          ("a count paired with the wrong bill in LIMITS item 1", f_pair_swap, "limits"),
          ("a title set beside the wrong bill in LIMITS item 1", f_title_swap, "limits"),
          ("the senator given as sponsor of a bill whose ids differ", f_sponsor, "limits"),
          ("a pronoun for the senator in a TEXT row of claims.tsv", f_text_pronoun, "words"),
          ("LH9-B2b and LH9-B2c joined in the TEXT row T3", f_text_joined, "sound"),
          ("a word the repository keeps out", f_kept_word, "words"),
          ("a picture too tall", f_shape, "shape"),
          ("README gives a size the picture does not have", f_readme_size, "shape"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("\"as first filed\" taken out of the big number's label", f_first_filed_label, "words"),
          ("a line's amended employer changed in the held table", f_amended_employer, "numbers"),
          ("the 10,500.00 changed in the held split", f_newest_table, "numbers"),
          ("the 10,500.00 changed in LIMITS item 1", f_newest_limits, "limits"),
          ("LIMITS item 1 moved below the lobbying item", f_item1_moved, "limits"),
          ("the doubled article put back in clean() (the article given twice before \"other caption track's line\")", f_doubled, "words"),
          ("\"paid\" in the entry's own words of a TEXT row", f_paid, "words"),
          ("67,000 in a TEXT row with no first reported, as first filed or 10,500", f_67000_bare, "words"),
          ("\"Anthropic donors\" in LIMITS.md's own words", f_donors, "words"),
          ("the sentence naming the published entry BK1 taken out of LIMITS item 1", f_bk1_gone, "limits"),
          ("the BK1 row of sources.tsv given another commit", f_bk1_commit, "inputs"),
          ("LIMITS item 7's label naming the captions again", f_item7_captions, "limits"),
          ("a share changed in the held table of the Banks Victory Fund", f_vf_share, "numbers"),
          ("the 22,000.00 changed in LIMITS item 5", f_vf_limits, "limits"),
          ("the sentence on the Banks Victory Fund taken out of LIMITS item 5", f_vf_gone, "limits"),
          ("the old accent sentence of the title put back", f_old_title, "words"),
          ("a wrong item number typed for the row note of elements.tsv", f_note_item, "limits")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH9_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        redo = plant(d) if plant else False
        if redo == "limits":
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_limits.py")], capture_output=True, text=True)
        elif redo:
            subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "make_record.py")], capture_output=True, text=True)
            if redo == "card":
                subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "build_card.py"), str(d / "build" / "spec.json"), str(d / "figure")], capture_output=True, text=True, cwd=d)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control; copies in {root.name})")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
