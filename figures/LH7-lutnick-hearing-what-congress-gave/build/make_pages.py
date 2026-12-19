#!/usr/bin/env python3
"""Make the text of each held government PDF, and the three crops the card shows.

    python3 -I -B build/make_pages.py

Reads the PDFs in record/. Writes, with poppler's pdftotext and pdftoppm:
  record/BUDGET-2026-APP-2-6.txt, record/BUDGET-2027-APP-2-6.txt
        the Budget Appendix pages, each page as its left column then its right column (pdftotext -layout, each column cut
        on its own, the running heads and feet left out), pages parted by a form feed: the pages are set in two columns
        and an appropriation's paragraph runs from the foot of one column to the head of the next
  record/PLAW-119publ74.txt
        the law in reading order (pdftotext without -layout), so that the side notes in the margin stand apart from the
        sentences; pages parted by a form feed
  record/HHRG-119-FA00-Wstate-KesslerJ-20260714.txt, record/HHRG-119-FA19-Wstate-KesslerJ-20250612-U1.txt,
  record/20260727_letter_to_bis_re_staffing_enforcement_reg_slowdown.txt
        pdftotext -layout
  crop1a.png, crop1b.png   Public Law 119-74, page 3 of the file: the paragraph's two heading lines, and the two lines that
                           carry the amount (the heading stands 20 lines above the amount, so they are two pieces)
  crop2.png                the Budget Appendix for fiscal 2026, page 11 of the file, right column: the two lines that carry
                           the amount requested
  record/crops.tsv         for each crop: the file, the page, the cut in points, the first and last line kept, the words
                           under the highlight
Each crop is cut to whole lines at 200 dots an inch; the highlighted words lie under a translucent tint (the letters stay as
printed). No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox).
"""
import csv, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
DPI = 200
TINT = (243, 217, 207)                                                             # the card's highlight colour
LAW, B26 = "PLAW-119publ74.pdf", "BUDGET-2026-APP-2-6.pdf"
# each crop: file, PDF, page, the words that open its first line, the words that close its last line, the stretches
# highlighted, and the column (x range in points) whose words it keeps
CROPS = [
    ("crop1a.png", LAW, 3, ["UREAU"], ["OPERATIONS", "AND", "ADMINISTRATION"], [], (60, 436)),
    ("crop1b.png", LAW, 3, ["to", "any", "price", "limitation"], ["expended:", "Pro-"], [["$235,000,000,"]], (60, 436)),
    ("crop2.png", B26, 11, ["without", "regard", "to", "any"], ["Provided,", "That", "the"], [["$303,000,000,"]], (306, 612)),
]


def run(*a):
    subprocess.run(list(a), check=True)


def texts(tmp):
    for stem in ("BUDGET-2026-APP-2-6", "BUDGET-2027-APP-2-6"):
        cols = []
        for x in (0, 306):
            run("pdftotext", "-layout", "-x", str(x), "-y", "45", "-W", "306", "-H", "740", str(REC / (stem + ".pdf")), f"{tmp}/{stem}.{x}.txt")
            cols.append(Path(f"{tmp}/{stem}.{x}.txt").read_text(encoding="utf-8").split("\f"))
        pages = [left.rstrip() + "\n\n" + right.rstrip() + "\n" for left, right in zip(*cols)]
        (REC / (stem + ".txt")).write_text("\f".join(pages[:len(cols[0]) - 1]) + "\f", encoding="utf-8")
    run("pdftotext", str(REC / LAW), str(REC / "PLAW-119publ74.txt"))
    for stem in ("HHRG-119-FA00-Wstate-KesslerJ-20260714", "HHRG-119-FA19-Wstate-KesslerJ-20250612-U1", "20260727_letter_to_bis_re_staffing_enforcement_reg_slowdown"):
        run("pdftotext", "-layout", str(REC / (stem + ".pdf")), str(REC / (stem + ".txt")))


def words_of(pdf, page, tmp):
    run("pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(REC / pdf), f"{tmp}/w.html")
    run("pdftoppm", "-r", str(DPI), "-f", str(page), "-l", str(page), "-png", str(REC / pdf), f"{tmp}/p")
    words = [(float(a), float(b), float(c), float(d), w.replace("&amp;", "&").replace("&#39;", "'")) for a, b, c, d, w in
             re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(f"{tmp}/w.html").read_text(encoding="utf-8"))]
    png = sorted(Path(tmp).glob("p*.png"))[-1]
    page_img = Image.open(png).convert("RGB"); png.unlink()
    return words, page_img


def main():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        texts(tmp)
        for name, pdf, pg, first, last, marks, (cx0, cx1) in CROPS:
            words, page = words_of(pdf, pg, tmp)
            words = [w for w in words if cx0 <= w[0] < cx1]                     # the column only
            texts_ = [w[4] for w in words]
            k = DPI / 72

            def find(seq, start=0):
                return next(i for i in range(start, len(texts_)) if texts_[i:i + len(seq)] == seq)
            a = find(first); b = find(last, a) + len(last) - 1
            kept = [w for w in words if words[a][1] - 3 < w[1] < words[b][1] + 3]
            tint = Image.new("RGB", page.size, (255, 255, 255))
            under = []
            for seq in marks:
                s = find(seq, a)
                assert s + len(seq) - 1 <= b, f"{name}: a highlight runs past the crop"
                under.append(" ".join(texts_[s:s + len(seq)]))
                for x0, y0, x1, y1, _ in words[s:s + len(seq)]:
                    tint.paste(TINT, (int(x0 * k) - 3, int(y0 * k) + 2, int(x1 * k) + 3, int(y1 * k) - 1))
            img = ImageChops.multiply(page, tint)
            x0 = min(w[0] for w in kept) - 6 if cx0 > 100 else 101.0
            x1 = max(w[2] for w in kept) + 6 if cx0 > 100 else 439.0             # the law's two pieces share one width
            y0 = min(w[1] for w in kept) + 0.5; y1 = max(w[3] for w in kept) - 0.5        # inside the word boxes' own leading
            img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / name, optimize=False)
            line_ys = sorted({round(w[1]) for w in kept})
            groups = []
            for y in line_ys:
                if groups and y - groups[-1][-1] <= 3: groups[-1].append(y)
                else: groups.append([y])
            def line(g):
                return " ".join(w[4] for w in sorted((w for w in kept if round(w[1]) in g), key=lambda w: w[0]))
            rows.append([name, pdf, pg, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(groups), line(groups[0]), line(groups[-1]), " | ".join(under)])
    with open(REC / "crops.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["crop", "file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "words_under_the_highlight"])
        w.writerows(rows)
    print("make_pages: 6 texts; " + "; ".join(f"{r[0]} {Image.open(HERE / r[0]).size}, {r[5]} lines" for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
