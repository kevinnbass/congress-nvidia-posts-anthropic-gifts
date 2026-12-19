#!/usr/bin/env python3
"""Make the text of the two pages of the bill the card shows, and the two crops.

    python3 -I -B build/make_pages.py

Reads record/BILLS-119s5493is.pdf (S. 5493 as introduced in the Senate, the Government Publishing Office's PDF). Writes, with
poppler's pdftotext -layout and pdftoppm:
  record/BILLS-119s5493is_p9_p18.txt  pages 9 and 18 of the file (section 8; section 15), parted by a form feed
  crop1.png   page 9: the lines of section 8(a) from "(a) IN GENERAL" to "subject to a mandatory pause; and", the word
              "shall" of 8(a)(1) under a translucent tint (the letters stay as printed)
  crop2.png   page 18: section 15 whole, from its heading "SEC. 15." to "infrastructure.", the words "may include" of 15(b)
              under the same tint
  record/crops.tsv  the file, the page, the cut in points, the lines kept, the first and last line, the words under the tint
The words and their places come from the PDF's own text layer (pdftotext -bbox); no text is recognised from a picture.
"""
import csv, html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
DPI = 200
TINT = (240, 196, 178)
PDF = "BILLS-119s5493is.pdf"
CROPS = [("crop1.png", 9, ["(a)", "I", "N", "G", "ENERAL", ".—During"], ["pause;", "and"], ["shall"]),
         ("crop2.png", 18, ["SEC.", "15.", "INTERNATIONAL"], ["computing", "infrastructure."], ["may", "include"])]


def run(*a):
    subprocess.run(list(a), check=True)


def main():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for p in (9, 18):
            run("pdftotext", "-layout", "-f", str(p), "-l", str(p), str(REC / PDF), f"{tmp}/t.txt")
            parts.append(Path(f"{tmp}/t.txt").read_text(encoding="utf-8").replace("\f", "").rstrip() + "\n")
        (REC / "BILLS-119s5493is_p9_p18.txt").write_text("\f".join(parts), encoding="utf-8")
        for name, pg, first, last, mark in CROPS:
            run("pdftotext", "-bbox", "-f", str(pg), "-l", str(pg), str(REC / PDF), f"{tmp}/w{pg}.html")
            run("pdftoppm", "-r", str(DPI), "-f", str(pg), "-l", str(pg), "-png", str(REC / PDF), f"{tmp}/p{pg}")
            words = [(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in
                     re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(f"{tmp}/w{pg}.html").read_text(encoding="utf-8"))]
            page = Image.open(sorted(Path(tmp).glob(f"p{pg}*.png"))[-1]).convert("RGB")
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
            y0 = min(w[1] for w in kept) - 2; y1 = max(w[3] for w in kept) + 1
            img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / name, optimize=False)
            ys = []
            for w in sorted(kept, key=lambda w: w[1]):
                if not ys or w[1] - ys[-1][-1] > 3: ys.append([w[1]])
                else: ys[-1].append(w[1])
            line = lambda g: " ".join(w[4] for w in sorted((w for w in kept if g[0] - 0.01 <= w[1] <= g[-1] + 0.01), key=lambda w: w[0]))
            rows.append([name, PDF, pg, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(ys), line(ys[0]), line(ys[-1]), " ".join(mark), " ".join(line(g) for g in ys)])
    with open(REC / "crops.tsv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar=None)
        wr.writerow(["crop", "file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "words_under_the_tint", "all_lines_kept"])
        for r in rows:
            wr.writerow(r)
    print("make_pages: 1 text; " + "; ".join(f"{r[0]} {Image.open(HERE / r[0]).size}, {r[5]} lines" for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
