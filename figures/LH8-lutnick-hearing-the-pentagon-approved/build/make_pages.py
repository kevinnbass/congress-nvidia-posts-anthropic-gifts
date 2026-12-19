#!/usr/bin/env python3
"""Make the text of each held government file, and the crop of page 1 of the House committee's disclosure the card shows.

    python3 -I -B build/make_pages.py

Reads the four government files held in record/: 15 CFR 750.3 as the electronic Code of Federal Regulations gives it for
Dec. 1, 2026 (ecfr_750_3_20261201.b.xml), 15 CFR 750.4 as the eCFR's page showed it when saved on Nov. 26, 2026
(ecfr_750_4_current_20261126.html), the House Foreign Affairs Committee's disclosure of Nov. 19, 2026
(hfac-ecra-disclosure-summary-20261119.pdf), and Executive Order 14347 of Sept. 5, 2025 as the Federal Register printed it
on Sept. 10, 2025 (fr-2025-17508.pdf). Writes:
  record/ecfr_750_3_20261201.txt            the section's text: tags taken out, entities decoded, one paragraph a line
  record/ecfr_750_4_current_20261126.txt    the page's text: scripts, styles and tags taken out, entities decoded, one block
                                            of text a line
  record/hfac-ecra-disclosure-summary-20261119.txt   the PDF's text layer in reading order (poppler's pdftotext, no
                                            layout option), pages parted by a form feed
  record/fr-2025-17508.txt                  the order's PDF's text layer, made the same way
  crop.png                                  page 1 of the disclosure at 600 dots an inch, cut to the whole second bullet of
                                            the page, every line of it, from its bullet and "BIS approved" to "and 4,000 for
                                            BYD."; under a translucent highlight (the letters stay as printed): "BIS approved"
                                            and the four companies' names
  record/crop.tsv                           the page, the cut in points, the lines kept, the words under the highlight
No text is recognised from a picture: the words' places come from the PDF's own text layer (pdftotext -bbox). The two
regulation files are electronic text with no page image, so the card typesets them and shows no crop of them.
"""
import csv, html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDF = "hfac-ecra-disclosure-summary-20261119.pdf"
EO = "fr-2025-17508.pdf"
XML = "ecfr_750_3_20261201.b.xml"
HTML = "ecfr_750_4_current_20261126.html"
PAGE, DPI = 1, 600
FIRST = ["BIS", "approved", "the", "export,"]                                    # the crop opens on the line these begin (the bullet's first)
LAST = ["BYD."]                                                                   # and ends on the line carrying this (the bullet's last)
MARKS = [["BIS", "approved"], ["Alibaba,"], ["Tencent"], ["Baidu,"], ["BYD."]]
TINT = (243, 217, 207)                                                           # the card's highlight colour


def page_text(raw):
    t = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return "\n".join(x for x in (" ".join(l.split()) for l in t.split("\n")) if x) + "\n"


def xml_text(raw):
    paras = re.findall(r"(?s)<(HEAD|P|CITA)[^>]*>(.*?)</\1>", raw)
    return "\n".join(" ".join(html.unescape(re.sub(r"<[^>]+>", "", body)).split()) for _, body in paras) + "\n"


def main():
    (REC / (Path(XML).name.replace(".b.xml", ".txt"))).write_text(xml_text((REC / XML).read_text(encoding="utf-8")), encoding="utf-8")
    (REC / (Path(HTML).stem + ".txt")).write_text(page_text((REC / HTML).read_text(encoding="utf-8")), encoding="utf-8")
    for pdf in (PDF, EO):
        subprocess.run(["pdftotext", str(REC / pdf), str(REC / (Path(pdf).stem + ".txt"))], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftotext", "-bbox", "-f", str(PAGE), "-l", str(PAGE), str(REC / PDF), tmp + "/w.html"], check=True)
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE), "-png", str(REC / PDF), tmp + "/p"], check=True)
        words = [(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', Path(tmp + "/w.html").read_text(encoding="utf-8"))]
        img = Image.open(next(Path(tmp).glob("p*.png"))).convert("RGB")
    texts = [w[4] for w in words]

    def find(seq, start=0):
        return next(i for i in range(start, len(texts)) if texts[i:i + len(seq)] == seq)
    a = find(FIRST); b = find(LAST, a) + len(LAST)
    k = DPI / 72
    line_of = lambda w: round(w[3])
    first_line, last_line = line_of(words[a]), line_of(words[b - 1])
    region = [w for w in words if first_line <= line_of(w) <= last_line]
    lines = {}
    for w in region:
        lines.setdefault(line_of(w), []).append(w)
    kept = [sorted(v) for _, v in sorted(lines.items())]
    tint = Image.new("RGB", img.size, (255, 255, 255))
    under = []
    for seq in MARKS:
        i = find(seq, a)
        assert i < b, seq
        ws = words[i:i + len(seq)]
        under.append(" ".join(w[4] for w in ws).rstrip(".,"))
        for ln in {line_of(w) for w in ws}:
            on = [w for w in ws if line_of(w) == ln]
            x0, x1 = min(w[0] for w in on), max(w[2] for w in on)
            last = max(on, key=lambda w: w[2])
            if last[4][-1] in ".,":          # the stop or comma after a name stays out of the highlight
                x1 -= 0.5 * (last[2] - last[0]) / len(last[4])
            box = (int(x0 * k) - 6, int(min(w[1] for w in on) * k) + 8, int(x1 * k) + 6, int(max(w[3] for w in on) * k) - 4)
            tint.paste(TINT, box)
    img = ImageChops.multiply(img, tint)
    x0 = min(w[0] for w in region) - 4; x1 = max(w[2] for w in region) + 4
    y0 = min(w[1] for w in region) - 2; y1 = max(w[3] for w in region) + 2
    img.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(HERE / "crop.png", optimize=False)
    line_text = [" ".join(w[4] for w in ln) for ln in kept]
    with open(REC / "crop.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writerow(["file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1", "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept", "text_kept", "words_under_the_highlight"])
        w.writerow([PDF, PAGE, f"{x0:.1f} {y0:.1f} {x1:.1f} {y1:.1f}", DPI, len(kept), line_text[0], line_text[-1], " ".join(line_text), " | ".join(under)])
    print(f"make_pages: 4 texts; crop.png {Image.open(HERE / 'crop.png').size}, {len(kept)} lines kept, {len(under)} stretches under the highlight")
    return 0


if __name__ == "__main__":
    sys.exit(main())
