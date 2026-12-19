#!/usr/bin/env python3
"""Show that build/check.py can fail: copy this entry, plant one fault in the copy, run the copy's check, and see that the
test named for that fault reports it. A control run on an untouched copy must pass.

    python3 -I -B build/planted_faults.py [--scratch FOLDER]

The copies' checks run with the caller's environment (headless Google Chrome needs HOME and CARD_SCRATCH set to writable
folders where the home folder is not). The copies are left in the scratch folder (default: the system's temporary folder).
The entry itself is not changed.
"""
import argparse, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def swap(path, old, new, count=-1):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{path.name}: nothing to change"
    path.write_text(text.replace(old, new, count), encoding="utf-8")


def f_vote(d):            # a vote changed in the held roll call: Warren's Nay made Yea
    swap(d / "record/senate_vote_119_2_00011.xml", "<last_name>Warren</last_name>\n      <first_name>Elizabeth</first_name>\n      <party>D</party>\n      <state>MA</state>\n      <vote_cast>Nay</vote_cast>",
         "<last_name>Warren</last_name>\n      <first_name>Elizabeth</first_name>\n      <party>D</party>\n      <state>MA</state>\n      <vote_cast>Yea</vote_cast>")


def f_seat(d):            # a senator added to the five: Senator Cramer put on the held subcommittee page
    swap(d / "record/sac_cjs_subcommittee.html", "Deb Fischer", "Kevin Cramer</a> <span>(R - ND)</span> <a>Deb Fischer", 1)


def f_bar_png(d):         # the picture's enacted bar painted longer than its figure: off the scale
    from PIL import Image, ImageDraw
    rows = [l.split("\t") for l in (d / "record/bars_drawn.tsv").read_text().splitlines()[1:]]
    left, y, track, w = (float(x) for x in rows[2][1:5])
    img = Image.open(d / "figure.png").convert("RGB"); colour = img.getpixel((int(left) + 3, round(y)))
    ImageDraw.Draw(img).rectangle([int(left), round(y) - 5, int(left + w) + 60, round(y) + 5], fill=colour)
    img.save(d / "figure.png")


def f_title(d):           # "20" typed as "21" in the title
    swap(d / "build/spec.json", '"{yea} of the {members} senators', '"21 of the {members} senators')


def f_limits2(d):         # LIMITS item 2 taken out (the items after it renumbered)
    p = d / "LIMITS.md"; t = p.read_text(encoding="utf-8")
    a = t.index("\n2. "); b = t.index("\n3. ")
    t = t[:a] + t[b:]
    for n in range(3, 8):
        t = t.replace(f"\n{n}. ", f"\n{n - 1}. ")
    p.write_text(t, encoding="utf-8")


def f_tall(d):            # the picture too tall
    from PIL import Image
    img = Image.open(d / "figure.png"); big = Image.new("RGB", (3000, 3800), "white"); big.paste(img, (0, 0)); big.save(d / "figure.png")
    w, h = big.size; swap(d / "README.md", "(3000 by ", f"({w} by {h} pixels) (3000 by ")


def f_readme_size(d):     # README's size changed
    t = (d / "README.md").read_text(encoding="utf-8")
    w, h = struct.unpack(">II", (d / "figure.png").read_bytes()[16:24])
    swap(d / "README.md", f"({w} by {h} pixels)", f"({w} by {h + 7} pixels)")


def f_jes(d):             # the statement's enacted total changed in the held lines
    swap(d / "record/fy26_cjs_jes_bis_lines.tsv", "191 , 000        303 , 000", "181 , 000        303 , 000")


def f_cut(d):             # the enacted sum called a cut on the card
    swap(d / "build/spec.json", "less than the budget asked.", "less than the budget asked: a cut.")


def f_quote(d):           # a word of the quotation changed
    swap(d / "build/quotes_spec.tsv", "[[And you have given me $235 million to run the enforcement and licensing", "[[And you have given me $235 million to run the enforcement and the licensing")


def f_limits_number(d):   # a figure in LIMITS.md that no row holds
    swap(d / "LIMITS.md", "$414,189,000 (row C27.amount)", "$441,189,000 (row C27.amount)")


def f_mark(d):            # one mark drawn larger than the others
    swap(d / "figure.html", '<span class="mk nv"', '<span class="mk nv" style="width:46px;height:46px"', 1)


def f_key(d):             # the key mark moved from Britt to Cramer in the drawn marks
    p = d / "record/marks_drawn.tsv"; rows = p.read_text().splitlines()
    rows[8] = rows[8].replace("\tyes\t", "\tno\t"); rows[11] = rows[11].replace("\tno\t", "\tyes\t")
    p.write_text("\n".join(rows) + "\n")


def f_pronoun(d):         # a pronoun for a named person
    swap(d / "LIMITS.md", "who voted yea (row ROLL.cramer)", "who voted yea (row ROLL.cramer); he")


def f_path(d):            # a folder of the maker's machine in a build file
    swap(d / "build/make_readme.py", '"""Write README.md', '"""(made in ' + '/' + 'home/someone/) Write README.md')


def f_bar_head(d):       # the second bar's head put back to "the Senate committee's": two committees sharing one word
    swap(d / "build/spec.json", "The Senate Appropriations Committee's bill offered", "The Senate committee's bill offered")


def rec_value(d, key, new):
    p = d / "record.tsv"; rows = p.read_text(encoding="utf-8").split("\n")
    i = next(i for i, r in enumerate(rows) if r.startswith(key + "\t"))
    c = rows[i].split("\t"); assert c[1] != new; c[1] = new; rows[i] = "\t".join(c)
    p.write_text("\n".join(rows), encoding="utf-8")


def f_text_pronoun(d):    # a pronoun for a named person in a TEXT row (outside quotation marks)
    swap(d / "claims.tsv", "in the Secretary's answer to Senator Cramer (turn 602", "in the Secretary's answer to Senator Cramer, who heard him (turn 602", 1)


def f_text_w(d):          # one of the texts' own words changed in build/text_record.tsv, record.tsv not following
    swap(d / "build/text_record.tsv", '"Senator Chris Van Hollen is its top Democrat."', '"Senator Chris Van Hollen is its top Republican."')


def f_text_key(d):        # a TEXT row resting on a row record.tsv does not have
    swap(d / "claims.tsv", "W.vh; SEAT.ranking; SEAT.fetched", "W.vh; SEAT.ranking; SEAT.fetched; SEAT.top_democrat")


def f_text_run(d):        # a run inside quotation marks that no row it rests on holds
    swap(d / "claims.tsv", '"top Democrat" is the text\'s word', '"top Democrat of the panel" is the text\'s word')


def f_text_readme(d):     # README.md saying "TEXT rows: none yet"
    swap(d / "README.md", "then the TEXT rows (T1 on)", "TEXT rows: none yet; then the TEXT rows (T1 on)")


def f_ranking(d):         # record.tsv SEAT.ranking naming another senator
    rec_value(d, "SEAT.ranking", "Ranking Member; Jack Reed; Democratic - Rhode Island")


def f_h_start(d):  rec_value(d, "H.start", "00:05:25")                                   # record.tsv H.start changed
def f_h_end(d):    rec_value(d, "H.end", "03:43:24")                                     # record.tsv H.end changed
def f_h_length(d): rec_value(d, "H.length", "10800 seconds; 3 hours 0 minutes")          # record.tsv H.length changed
def f_h_quoted(d): rec_value(d, "H.quoted_at", "03:00:08; 1 hours 44 minutes after H.start; 33 minutes before H.end")  # H.quoted_at changed
def f_h_share(d):  rec_value(d, "H.quoted_share", "93%")                                  # record.tsv H.quoted_share changed
def f_history(d):  rec_value(d, "L.history", "8; 13; 16")                                # record.tsv L.history changed


def f_note_grey(d):       # the note under the number put back in grey at 28 px
    t = (d / "figure.html").read_text(encoding="utf-8")
    import re
    assert re.search(r"\.note\{font-size:\d+px;line-height:1\.25;color:#141413;", t)
    (d / "figure.html").write_text(re.sub(r"\.note\{font-size:\d+px;line-height:1\.25;color:#141413;", ".note{font-size:28px;line-height:1.25;color:#77736a;", t, count=1), encoding="utf-8")


def f_w_pronoun(d):       # a pronoun put back into a W row: "him" at the end of W.looked (build/text_record.tsv and record.tsv alike)
    swap(d / "build/text_record.tsv", '"So I looked up who gave it to"', '"So I looked up who gave it to him."')
    swap(d / "record.tsv", '"So I looked up who gave it to"', '"So I looked up who gave it to him."')


def f_limits_quoted_pronoun(d):   # a pronoun put back into LIMITS.md inside a quotation of the texts
    swap(d / "LIMITS.md", '"said so to their faces" are remarks', '"said so to their faces" and "He told them he thinks" are remarks')


def f_question_them(d):   # the long post's question with "them" in place of "themselves" (build/text_record.tsv and record.tsv alike): not one of the kept runs
    for name in ("build/text_record.tsv", "record.tsv"):
        swap(d / name, "hold themselves accountable for it?", "hold them accountable for it?")

def f_nay_circle(d):      # nay drawn as a plain filled circle: told from yea by colour alone
    swap(d / "figure.html", "background:#b9b3a6;border-color:#b9b3a6;border-radius:3px}", "background:#b9b3a6;border-color:#b9b3a6;border-radius:50%}")


def f_key_circle(d):      # the key's nay drawn as a circle while the marks are squares
    swap(d / "figure.html", ".sw.nay{background:#b9b3a6;border-radius:2px}", ".sw.nay{background:#b9b3a6}")


def f_count_small(d):     # the count lines set smaller than the bars' labels
    swap(d / "figure.html", "row-gap:2px;font-size:30px;", "row-gap:2px;font-size:22px;")


def f_originals_row(d):   # a file sources.tsv names as held taken out of record/originals.tsv
    p = d / "record/originals.tsv"; rows = p.read_text(encoding="utf-8").splitlines()
    keep = [r for r in rows if not r.startswith("lake_senate_rollcalls_20260112_15.tsv\t")]; assert len(keep) == len(rows) - 1
    p.write_text("\n".join(keep) + "\n", encoding="utf-8")


def f_straight(d):        # one curly mark of the law's short title straightened in record.tsv
    swap(d / "record.tsv", "Appropriations Act, 2026’’.", "Appropriations Act, 2026’'.")


FAULTS = [("control: an untouched copy", None, None),
          ("a vote changed in the held roll call", f_vote, "roll"),
          ("a senator added to the five on the held subcommittee page", f_seat, "seats"),
          ("the enacted bar painted off the scale", f_bar_png, "bars"),
          ("20 typed as 21 in the title", f_title, "roll"),
          ("LIMITS item 2 taken out", f_limits2, "limits"),
          ("the picture too tall", f_tall, "shape"),
          ("README's size changed", f_readme_size, "shape"),
          ("the statement's enacted total changed in the held lines", f_jes, "numbers"),
          ("the enacted sum called a cut", f_cut, "words"),
          ("a word of the quotation changed", f_quote, "sound"),
          ("a figure in LIMITS.md that no row holds", f_limits_number, "numbers"),
          ("one mark drawn larger", f_mark, "alike"),
          ("a key mark under a senator not on the subcommittee", f_key, "seats"),
          ("a pronoun for a named person", f_pronoun, "words"),
          ("a folder of the maker's machine in a build file", f_path, "paths"),
          ("the second bar's head put back to the Senate committee's", f_bar_head, "bars"),
          ("a pronoun for a named person in a TEXT row", f_text_pronoun, "words"),
          ("one of the texts' own words changed in build/text_record.tsv", f_text_w, "text"),
          ("a TEXT row resting on a row record.tsv does not have", f_text_key, "text"),
          ("a quoted run in a TEXT row that no row it rests on holds", f_text_run, "text"),
          ("README.md saying TEXT rows: none yet", f_text_readme, "text"),
          ("record.tsv SEAT.ranking naming another senator", f_ranking, "seats"),
          ("record.tsv H.start changed", f_h_start, "hearing"),
          ("record.tsv H.end changed", f_h_end, "hearing"),
          ("record.tsv H.length changed", f_h_length, "hearing"),
          ("record.tsv H.quoted_at changed", f_h_quoted, "hearing"),
          ("record.tsv H.quoted_share changed", f_h_share, "hearing"),
          ("record.tsv L.history changed", f_history, "numbers"),
          ("the note under the number put back in grey", f_note_grey, "marks"),
          ("a pronoun put back into a W row", f_w_pronoun, "pronoun"),
          ("a pronoun put back into LIMITS.md inside a quotation of the texts", f_limits_quoted_pronoun, "pronoun"),
          ("the question of the long post given them for themselves", f_question_them, "pronoun"),
          ("nay drawn as a plain filled circle", f_nay_circle, "alike"),
          ("the key's nay drawn as a circle", f_key_circle, "alike"),
          ("the count lines set smaller than the bars' labels", f_count_small, "marks"),
          ("a held file taken out of record/originals.tsv", f_originals_row, "inputs"),
          ("one curly mark of L.short straightened in record.tsv", f_straight, "letters")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default=tempfile.gettempdir())
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="LH17_planted_faults_", dir=a.scratch))
    missed = 0
    for i, (what, plant, expect) in enumerate(FAULTS):
        d = root / f"copy{i}"
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        if plant: plant(d)
        out = subprocess.run([sys.executable, "-I", "-B", str(d / "build" / "check.py")], capture_output=True, text=True, env=dict(os.environ)).stdout
        faulted = [line.split()[0] for line in out.splitlines() if " FAULT" in line]
        last = out.strip().splitlines()[-1] if out.strip() else "no output"
        ok = (not faulted and "check: PASS" in last) if expect is None else (expect in faulted and "check: FAIL" in last)
        missed += 0 if ok else 1
        print(f"{'ok    ' if ok else 'MISSED'} {what}: " + ("passes" if expect is None and ok else f"expected a fault in {expect}; faults in: {', '.join(faulted) or 'none'}") + f" [{last}]")
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(FAULTS) - 1} faults and a control)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
