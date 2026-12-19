#!/usr/bin/env python3
"""Make the text of each held government file, and the crop of the affiliates rule's first page that the card shows.

    python3 -I -B build/make_pages.py

Reads the government files held in record/: the affiliates rule as printed in the Federal Register of Sept. 30, 2025
(fr-2025-19001.pdf), the suspension of Nov. 12, 2025 (fr-2025-19846.pdf), the extension of Nov. 9, 2026 (fr-2026-22793.pdf)
and the White House fact sheet dated Nov. 1, 2025 as saved (wh-factsheet-china-deal.html). Writes:
  record/fr-2025-19001.txt, record/fr-2025-19846.txt,   the text layer of each PDF in reading order (poppler's pdftotext,
  record/fr-2026-22793.txt                              no layout option, so each column is read top to bottom), pages
                                                        parted by a form feed
  record/fr-2025-19846.words.txt                        the suspension's words as the PDF places them (pdftotext -bbox), one
                                                        space between words, pages parted by a form feed: pdftotext joins a
                                                        word broken at a line's end ("one-" / "year" as "oneyear"); the word
                                                        places keep the hyphen
  record/wh-factsheet-china-deal.txt                    the fact sheet's text: the page with its scripts, styles and tags
                                                        taken out and its entities decoded, one block of text a line
  crop.png                                              page 1 of the affiliates rule at 600 dots an inch, cut to the whole
                                                        lines of the rule's heading in its column, from the title's first
                                                        line to the ACTION line; the title's words "Affiliates of Certain
                                                        Listed Entities" and the AGENCY line's "Bureau of Industry and
                                                        Security," under a translucent highlight (the letters stay as printed)
  record/crop.tsv                                       the page, the cut in points, the lines kept, the words under the highlight
No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox).
"""
import csv, html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDFS = ["fr-2025-19001.pdf", "fr-2025-19846.pdf", "fr-2026-22793.pdf"]
WORDS = "fr-2025-19846.pdf"
PAGES = ["wh-factsheet-china-deal.html"]
RULE, PAGE, DPI = PDFS[0], 1, 600
TOP = ["Expansion", "of", "End-User", "Controls", "To"]                      # the crop opens at the title's first line
END = ["ACTION", ":", "Interim", "final", "rule."]                           # and ends with the ACTION line
MARKS = [(["Affiliates", "of", "Certain", "Listed", "Entities"], None),      # the title's words under the highlight
         (["Bureau", "of", "Industry", "and", "Security,"], ["AGENCY", ":"])]  # the AGENCY line's, found after "AGENCY:"
TINT = (243, 217, 207)                                                       # the card's highlight colour
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def page_text(raw):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return "\n".join(x for x in (" ".join(l.split()) for l in t.split("\n")) if x) + "\n"


def bbox(pdf, tmp, first=None):
    args = ["pdftotext", "-bbox"] + (["-f", str(first), "-l", str(first)] if first else []) + [str(pdf), tmp + "/w.html"]
    subprocess.run(args, check=True)
    raw = Path(tmp + "/w.html").read_text(encoding="utf-8")
    return [[(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in WORD.findall(pg)] for pg in raw.split("<page ")[1:]]


def main():
    for name in PDFS:
        subprocess.run(["pdftotext", str(REC / name), str(REC / (Path(name).stem + ".txt"))], check=True)
    for name in PAGES:
        (REC / (Path(name).stem + ".txt")).write_text(page_text((REC / name).read_text(encoding="utf-8")), encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        pages = bbox(REC / WORDS, tmp)
        (REC / (Path(WORDS).stem + ".words.txt")).write_text("\f".join(" ".join(w[4] for w in pg) + "\n" for pg in pages), encoding="utf-8")
        words = bbox(REC / RULE, tmp, PAGE)[0]
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE), "-png", str(REC / RULE), tmp + "/p"], check=True)
        img = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    texts = [w[4] for w in words]
    def find(seq, start=0):
        return next(i for i in range(start, len(texts)) if texts[i:i + len(seq)] == seq)
    top = find(TOP); end = find(END, top) + len(END)
    k = DPI / 72
    def by_line(ws):
        lines = {}
        for w in ws:
            key = next((y for y in lines if abs(y - w[3]) < 2.5), w[3])     # one line: the same baseline, small caps aside
            lines.setdefault(key, []).append(w)
        return [sorted(v) for _, v in sorted(lines.items())]
    tint = Image.new("RGB", img.size, (255, 255, 255))
    under, nlines = [], 0
    for seq, after in MARKS:
        a = find(seq, find(after, top) if after else top); b = a + len(seq)
        assert top <= a and b <= end, "a highlight outside the crop"
        under.append(" ".join(texts[a:b]))
        for ln in by_line(words[a:b]):
            nlines += 1
            box = (int(min(x[0] for x in ln) * k) - 6, int(min(x[1] for x in ln) * k) + 6, int(max(x[2] for x in ln) * k) + 6, int(max(x[3] for x in ln) * k) - 2)
            tint.paste(TINT, box)
    img = ImageChops.multiply(img, tint)
    region = words[top:end]
    kept = by_line(region)
    x0 = min(w[0] for w in region) - 4; x1 = max(w[2] for w in region) + 4
    y0 = min(w[1] for w in region) - 1.5; y1 = max(w[3] for w in region) + 1.0
    img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / "crop.png", optimize=False)
    line_text = [" ".join(w[4] for w in ln).replace("AGENCY :", "AGENCY:").replace("ACTION :", "ACTION:") for ln in kept]
    with open(REC / "crop.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writerow(["file", "page_of_the_file", "column", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "lines", "words_under_the_highlight"])
        w.writerow([RULE, PAGE, 1 if x1 < 230 else "more than one", f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(kept), line_text[0], line_text[-1], " / ".join(line_text), " | ".join(under)])
    print(f"make_pages: {len(PDFS) + len(PAGES) + 1} texts; crop.png {Image.open(HERE / 'crop.png').size}, {len(kept)} lines kept, highlight on {nlines} lines: {' | '.join(under)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
