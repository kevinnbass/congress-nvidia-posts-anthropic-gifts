#!/usr/bin/env python3
"""Make the text of each held government file, and the crop of the diffusion rule's first page that the card shows.

    python3 -I -B build/make_pages.py

Reads the government files held in record/: the AI diffusion rule as printed in the Federal Register of Jan. 15, 2025
(fr-2025-00636.pdf), the remote access rule as printed on Nov. 19, 2026 (fr-2026-23529.pdf) and the Commerce Department's
release page dated May 13, 2025 (bis-pr-20250513.html); also the same release as a PDF dated May 12, 2025
(bis-release-pdf-20250512.pdf) and the joint statement of the Commerce and Justice Departments on Megaspeed
(doj-joint-statement-megaspeed.html). The Justice Department's release of the superseding indictment is held as a text copy
(doj-superseding-20261208.txt) and needs no text made. Writes:
  record/fr-2025-00636.txt, record/fr-2026-23529.txt   the text layer of each PDF in reading order (poppler's pdftotext,
                                                        no layout option, so each column is read top to bottom), pages
                                                        parted by a form feed
  record/bis-release-pdf-20250512.txt                   the text layer of the release's PDF, as for the rules
  record/doj-joint-statement-megaspeed.txt              the joint statement's text, made as the release page's below
  record/bis-pr-20250513.txt                            the release's text: the page with its scripts, styles and tags taken
                                                        out and its entities decoded, one block of text a line
  crop.png                                              page 1 of the 2025 rule at 600 dots an inch, cut to the whole lines of
                                                        its DATES paragraph from "DATES:" to the line that carries "2025,"
                                                        after "May 15,"; the words "are not required ... May 15, 2025," under
                                                        a translucent highlight (the letters stay as printed)
  record/crop.tsv                                       the page, the cut in points, the lines kept, the words under the highlight
No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox).
"""
import csv, html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDFS = ["fr-2025-00636.pdf", "fr-2026-23529.pdf", "bis-release-pdf-20250512.pdf"]
RELEASE = "bis-pr-20250513.html"
PAGES = [RELEASE, "doj-joint-statement-megaspeed.html"]
PAGE, DPI = 1, 600
ABOVE = ["DATES", ":"]                                                        # the crop opens at the paragraph's head
FIRST = ["are", "not", "required", "to", "comply"]                           # the highlight opens with these words
LAST = ["until", "May", "15,", "2025,"]                                       # and ends with these (the line carrying "2025,")
TINT = (243, 217, 207)                                                       # the card's highlight colour


def release_text(raw):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return "\n".join(x for x in (" ".join(l.split()) for l in t.split("\n")) if x) + "\n"


def main():
    for name in PDFS:
        subprocess.run(["pdftotext", str(REC / name), str(REC / (Path(name).stem + ".txt"))], check=True)
    for name in PAGES:
        (REC / (Path(name).stem + ".txt")).write_text(release_text((REC / name).read_text(encoding="utf-8")), encoding="utf-8")
    pdf = REC / PDFS[0]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftotext", "-bbox", "-f", str(PAGE), "-l", str(PAGE), str(pdf), tmp + "/w.html"], check=True)
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE), "-png", str(pdf), tmp + "/p"], check=True)
        words = [(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(tmp + "/w.html").read_text())]
        img = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    texts = [w[4] for w in words]
    def find(seq, start=0):
        return next(i for i in range(start, len(texts)) if texts[i:i + len(seq)] == seq)
    top = find(ABOVE); a = find(FIRST, top); b = find(LAST, a) + len(LAST)
    k = DPI / 72
    def by_line(ws):
        lines = {}
        for w in ws:
            key = next((y for y in lines if abs(y - w[3]) < 2.5), w[3])     # one line: the same baseline, small caps aside
            lines.setdefault(key, []).append(w)
        return [sorted(v) for _, v in sorted(lines.items())]
    tint = Image.new("RGB", img.size, (255, 255, 255))
    marked_lines = by_line(words[a:b])
    for ln in marked_lines:
        box = (int(min(x[0] for x in ln) * k) - 6, int(min(x[1] for x in ln) * k) + 6, int(max(x[2] for x in ln) * k) + 6, int(max(x[3] for x in ln) * k) - 2)
        tint.paste(TINT, box)
    img = ImageChops.multiply(img, tint)
    region = words[top:b]
    last_y = words[b - 1][3]
    region += [w for w in words[b:] if abs(w[3] - last_y) < 2.5 and w[0] < 230]   # the rest of the last line kept, same column
    kept = by_line(region)
    x0 = min(w[0] for w in region) - 4; x1 = max(w[2] for w in region) + 4
    y0 = min(w[1] for w in region) - 1.5; y1 = max(w[3] for w in region) + 1.0
    img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / "crop.png", optimize=False)
    line_text = [" ".join(w[4] for w in ln).replace("DATES :", "DATES:") for ln in kept]
    with open(REC / "crop.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writerow(["file", "page_of_the_file", "column", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "words_under_the_highlight"])
        w.writerow([PDFS[0], PAGE, 1 if x1 < 230 else "more than one", f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(kept), line_text[0], line_text[-1], " ".join(texts[a:b])])
    print(f"make_pages: {len(PDFS) + len(PAGES)} texts; crop.png {Image.open(HERE / 'crop.png').size}, {len(kept)} lines kept, {b - a} words under the highlight on {len(marked_lines)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
