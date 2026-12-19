#!/usr/bin/env python3
"""Make the text of each held PDF, and the crop of the Bureau's page that the card shows.

    python3 -I -B build/make_pages.py

Reads the three PDFs held in record/ (the Bureau of Industry and Security's annual reports for fiscal 2025 and 2023 and
the Secretary's written testimony). Writes, with poppler's pdftotext and pdftoppm:
  record/<name>.txt        the text layer of each PDF (pdftotext -layout), pages parted by a form feed
  crop.png                 page 3 of the FY 2025 report at 200 dots an inch, cut to the bullet line and the passage under it,
                           the passage's two sentences under a translucent highlight (the letters stay as printed)
  record/crop.tsv          the page, the cut in points, and the words under the highlight in reading order
No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox).
"""
import csv, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDFS = ["fy2025-bis-annual-report.pdf", "bis-fiscal-year-2023-annual-report.pdf", "Lutnick-Testimony-12-17-26.pdf"]
PAGE, DPI = 3, 200
FIRST = ["In", "calendar", "year", "2025,", "BIS", "imposed", "penalties"]       # the passage opens with these words
LAST = ["were", "approximately", "$16", "million."]                              # and ends with these
ABOVE = ["A", "major", "ramp-up", "in", "enforcement."]                           # the bullet line kept above it
TINT = (243, 217, 207)                                                             # the card's highlight colour


def main():
    for name in PDFS:
        out = REC / (Path(name).stem + ".txt")
        subprocess.run(["pdftotext", "-layout", str(REC / name), str(out)], check=True)
    pdf = REC / PDFS[0]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftotext", "-bbox", "-f", str(PAGE), "-l", str(PAGE), str(pdf), tmp + "/w.html"], check=True)
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE), "-png", str(pdf), tmp + "/p"], check=True)
        words = [(float(a), float(b), float(c), float(d), w) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(tmp + "/w.html").read_text())]
        img = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    texts = [w[4].replace("&amp;", "&") for w in words]
    def find(seq, start=0):
        return next(i for i in range(start, len(texts)) if texts[i:i + len(seq)] == seq)
    a = find(FIRST); b = find(LAST, a) + len(LAST); top = find(ABOVE)
    k = DPI / 72
    marked = words[a:b]
    lines = {}
    for x0, y0, x1, y1, w in marked:
        lines.setdefault(round(y0), []).append((x0, y0, x1, y1))
    tint = Image.new("RGB", img.size, (255, 255, 255))
    for boxes in lines.values():
        box = (int(min(x[0] for x in boxes) * k) - 3, int(min(x[1] for x in boxes) * k) + 2, int(max(x[2] for x in boxes) * k) + 3, int(max(x[3] for x in boxes) * k) - 1)
        tint.paste(TINT, box)
    img = ImageChops.multiply(img, tint)
    region = words[top:b]
    bullet = [w for w in words if abs(w[1] - words[top][1]) < 3]       # everything on the bullet's line, its dot included
    x0 = min(w[0] for w in region + bullet) - 10; x1 = max(w[2] for w in region) + 10
    y0 = min(w[1] for w in region) + 0.5; y1 = max(w[3] for w in region) - 0.5      # inside the word boxes' own leading, so no neighbouring line is cut through
    img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / "crop.png", optimize=False)
    with open(REC / "crop.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "words_under_the_highlight", "line_kept_above"])
        w.writerow([PDFS[0], PAGE, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, " ".join(t for t in texts[a:b]), " ".join(texts[top:top + len(ABOVE)])])
    print(f"make_pages: {len(PDFS)} texts; crop.png {Image.open(HERE / 'crop.png').size}, {b - a} words under the highlight on {len(lines)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
