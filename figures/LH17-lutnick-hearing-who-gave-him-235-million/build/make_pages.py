#!/usr/bin/env python3
"""Make the texts of the pages read from two held PDFs, and the crop the card shows.

    python3 -I -B build/make_pages.py

Reads record/fy26_cjs_senate_report.pdf (S. Rept. 119-44) and record/cjsfy2027.pdf (the Senate Appropriations Committee's
print of its fiscal 2027 bill). Writes, with poppler's pdftotext -layout and pdftoppm:
  record/fy26_cjs_senate_report_p1_p14.txt   pages 1 and 14 of the report (its number and date; the Bureau's paragraph),
                                             parted by a form feed
  record/cjsfy2027_p1_p4_p5.txt              pages 1, 4 and 5 of the print (the notice of the print; the Bureau's paragraph)
  crop1.png        the report, page 14: the three lines from "The Committee's recommendation provides" to "enacted level.",
                   the sentence's words to "Security" under a translucent tint (the letters stay as printed)
  record/crops.tsv the file, the page, the cut in points, the lines kept, the words under the highlight
The PDFs' texts and the words' places come from their own text layers (pdftotext -bbox); no text is recognised from a picture.
(The other texts in record/ are held unchanged from the entry LH7; this script does not make them.)
"""
import csv, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
DPI = 200
TINT = (243, 217, 207)
REPORT, PRINT27 = "fy26_cjs_senate_report.pdf", "cjsfy2027.pdf"
CROP = ("crop1.png", REPORT, 14, ["The", "Committee’s", "recommendation", "provides"], ["enacted", "level."],
        ["The", "Committee’s", "recommendation", "provides", "$211,000,000", "for", "the", "Bureau", "of", "Industry", "and", "Security"])


def run(*a):
    subprocess.run(list(a), check=True)


def text_of(pdf, pages, out, tmp):
    parts = []
    for p in pages:
        run("pdftotext", "-layout", "-f", str(p), "-l", str(p), str(REC / pdf), f"{tmp}/t.txt")
        parts.append(Path(f"{tmp}/t.txt").read_text(encoding="utf-8").replace("\f", "").rstrip() + "\n")
    (REC / out).write_text("\f".join(parts), encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        text_of(REPORT, (1, 14), "fy26_cjs_senate_report_p1_p14.txt", tmp)
        text_of(PRINT27, (1, 4, 5), "cjsfy2027_p1_p4_p5.txt", tmp)
        name, pdf, pg, first, last, mark = CROP
        run("pdftotext", "-bbox", "-f", str(pg), "-l", str(pg), str(REC / pdf), f"{tmp}/w.html")
        run("pdftoppm", "-r", str(DPI), "-f", str(pg), "-l", str(pg), "-png", str(REC / pdf), f"{tmp}/p")
        words = [(float(a), float(b), float(c), float(d), w.replace("&amp;", "&").replace("&#39;", "'")) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(f"{tmp}/w.html").read_text(encoding="utf-8"))]
        page = Image.open(sorted(Path(tmp).glob("p*.png"))[-1]).convert("RGB")
    t = [w[4] for w in words]
    find = lambda seq, s=0: next(i for i in range(s, len(t)) if t[i:i + len(seq)] == seq)
    a = find(first); b = find(last, a) + len(last) - 1
    kept = [w for w in words if words[a][1] - 3 < w[1] < words[b][1] + 3]
    k = DPI / 72
    tint = Image.new("RGB", page.size, (255, 255, 255))
    s = find(mark, a)
    for x0, y0, x1, y1, _ in words[s:s + len(mark)]:
        tint.paste(TINT, (int(x0 * k) - 3, int(y0 * k) + 2, int(x1 * k) + 3, int(y1 * k) - 1))
    img = ImageChops.multiply(page, tint)
    x0 = min(w[0] for w in kept) - 6; x1 = max(w[2] for w in kept) + 6
    y0 = min(w[1] for w in kept) - 1; y1 = max(w[3] for w in kept) - 0.5        # inside the lines' own leading
    img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / name, optimize=False)
    ys = []
    for w in sorted(kept, key=lambda w: w[1]):
        if not ys or w[1] - ys[-1][-1] > 3: ys.append([w[1]])
        else: ys[-1].append(w[1])
    line = lambda g: " ".join(w[4] for w in sorted((w for w in kept if g[0] - 0.01 <= w[1] <= g[-1] + 0.01), key=lambda w: w[0]))
    with open(REC / "crops.tsv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, delimiter="\t", lineterminator="\n")
        wr.writerow(["crop", "file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "words_under_the_highlight"])
        wr.writerow([name, pdf, pg, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(ys), line(ys[0]), line(ys[-1]), " ".join(mark)])
    print(f"make_pages: 2 texts; {name} {Image.open(HERE / name).size}, {len(ys)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
