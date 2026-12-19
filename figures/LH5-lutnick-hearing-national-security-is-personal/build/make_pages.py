#!/usr/bin/env python3
"""Make the text of the Secretary's written testimony, and the two crops of its page 1 that the card shows.

    python3 -I -B build/make_pages.py

Reads record/Lutnick-Testimony-12-17-26.pdf. Writes, with poppler's pdftotext and pdftoppm:
  record/Lutnick-Testimony-12-17-26.txt   the text layer (pdftotext -layout), pages parted by a form feed
  crop1.png, crop2.png                    page 1 at 200 dots an inch, each cut to whole lines; the key sentences under a
                                          translucent highlight (the letters stay as printed)
  record/crops.tsv                        for each crop: the page, the cut in points, the first and last line kept, and
                                          the words under each highlight in reading order (stretches parted by " | ")
No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox).
"""
import csv, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDF = "Lutnick-Testimony-12-17-26.pdf"
PAGE, DPI = 1, 200
TINT = (243, 217, 207)                                                             # the card's highlight colour
# each crop: its file, the words that open its first line, the words that close its last line, the stretches highlighted
CROPS = [
    ("crop1.png", "National security is personal to me.".split(), "he was 36.".split(),
     ["National security is personal to me.".split(),
      "terrorists murdered 658 of my friends and colleagues at my old firm Cantor Fitzgerald.".split()]),
    ("crop2.png", "That day, I learned".split(), "Not now. Not ever.".split(),
     ["So, I will not sit quietly while I am called soft on national security. Not now. Not ever.".split()]),
]


def main():
    subprocess.run(["pdftotext", "-layout", str(REC / PDF), str(REC / (Path(PDF).stem + ".txt"))], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftotext", "-bbox", "-f", str(PAGE), "-l", str(PAGE), str(REC / PDF), tmp + "/w.html"], check=True)
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE), "-png", str(REC / PDF), tmp + "/p"], check=True)
        words = [(float(a), float(b), float(c), float(d), w.replace("&amp;", "&").replace("&#39;", "'")) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(tmp + "/w.html").read_text())]
        page = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    texts = [w[4] for w in words]
    k = DPI / 72

    def find(seq, start=0):
        return next(i for i in range(start, len(texts)) if texts[i:i + len(seq)] == seq)

    def line_of(i):
        return [w for w in words if abs(w[1] - words[i][1]) < 3]
    rows = []
    for name, first, last, marks in CROPS:
        a = find(first); b = find(last, a) + len(last) - 1
        kept = [w for w in words if words[a][1] - 3 < w[1] < words[b][1] + 3]         # every word on the lines from the first to the last
        tint = Image.new("RGB", page.size, (255, 255, 255))
        under = []
        for seq in marks:
            s = find(seq, a)
            assert s + len(seq) - 1 <= b + 0, f"{name}: a highlight runs past the crop"
            under.append(" ".join(texts[s:s + len(seq)]))
            lines = {}
            for x0, y0, x1, y1, _ in words[s:s + len(seq)]:
                lines.setdefault(round(y0), []).append((x0, y0, x1, y1))
            for boxes in lines.values():
                tint.paste(TINT, (int(min(x[0] for x in boxes) * k) - 3, int(min(x[1] for x in boxes) * k) + 2,
                                  int(max(x[2] for x in boxes) * k) + 3, int(max(x[3] for x in boxes) * k) - 1))
        img = ImageChops.multiply(page, tint)
        x0 = min(w[0] for w in kept) - 10; x1 = max(w[2] for w in kept) + 10
        y0 = min(w[1] for w in kept) + 0.5; y1 = max(w[3] for w in kept) - 0.5        # inside the word boxes' own leading
        img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / name, optimize=False)
        first_line = " ".join(w[4] for w in sorted(line_of(a)))
        last_line = " ".join(w[4] for w in sorted(line_of(b)))
        nlines = len({round(w[1]) for w in kept})
        rows.append([name, PDF, PAGE, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, nlines, first_line, last_line, " | ".join(under)])
    with open(REC / "crops.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["crop", "file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "words_under_the_highlight"])
        w.writerows(rows)
    print("make_pages: 1 text; " + "; ".join(f"{r[0]} {Image.open(HERE / r[0]).size}, {r[5]} lines" for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
