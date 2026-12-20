#!/usr/bin/env python3
"""Extract the page text and the highlighted referral from the Senate bill PDF."""

import csv
from io import BytesIO
from pathlib import Path
import subprocess
from typing import NamedTuple
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
PDF = "BILLS-119s1705is.pdf"
PAGE = 1
DPI = 600
TINT = (243, 217, 207)
REFERRAL = (
    "introduced the following bill; which was read twice and referred to the "
    "Committee on Banking, Housing, and Urban Affairs"
)


class Word(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float
    text: str


def extract(mode):
    return subprocess.check_output([
        "pdftotext", "-f", str(PAGE), "-l", str(PAGE), "-enc", "UTF-8",
        mode, str(REC / PDF), "-",
    ])


def locate(words, phrase):
    tokens = phrase.split()
    for i in range(len(words) - len(tokens) + 1):
        span = words[i:i + len(tokens)]
        if [word.text for word in span] == tokens:
            return span
    raise ValueError(f"Page {PAGE} does not contain {phrase!r}")


def render(bounds, marked):
    # Poppler uses points for the text layer and pixels for the page image.
    scale = DPI / 72
    x, y, right, bottom = (int(point * scale) for point in bounds)
    raster = subprocess.check_output([
        "pdftoppm", "-singlefile", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE),
        "-x", str(x), "-y", str(y), "-W", str(right - x), "-H", str(bottom - y),
        "-png", str(REC / PDF),
    ])
    with Image.open(BytesIO(raster)) as original:
        crop = original.convert("RGB")
    tint = Image.new("RGB", crop.size, "white")
    for word in marked:
        tint.paste(TINT, (
            int(word.left * scale) - x - 6, int(word.top * scale) - y + 4,
            int(word.right * scale) - x + 6, int(word.bottom * scale) - y - 2,
        ))
    return ImageChops.multiply(crop, tint)


def main():
    text = extract("-layout").decode("utf-8").replace("\f", "").rstrip() + "\n"
    page = ET.fromstring(extract("-bbox"))
    words = [
        Word(float(node.get("xMin")), float(node.get("yMin")),
             float(node.get("xMax")), float(node.get("yMax")), node.text)
        for node in page.findall(".//{*}word")
    ]
    # The date uses small capitals. Poppler separates the first letter of May.
    first = locate(words, "M AY 8, 2025")[0]
    marked = locate(words, REFERRAL)
    kept = [w for w in words if first.top - 3 < w.top < marked[-1].top + 3]
    bounds = (min(w.left for w in kept) - 6, min(w.top for w in kept) - 4,
              max(w.right for w in kept) + 6, max(w.bottom for w in kept) + 3)
    lines = []
    for word in sorted(kept, key=lambda w: w.top):
        if not lines or word.top - lines[-1][-1].top > 3:
            lines.append([])
        lines[-1].append(word)
    line_text = [" ".join(w.text for w in sorted(line, key=lambda w: w.left)) for line in lines]

    image = render(bounds, marked)
    (REC / "BILLS-119s1705is_p1.txt").write_bytes(text.encode("utf-8"))
    image.save(HERE / "crop1.png", optimize=False)
    with (REC / "crops.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["crop", "file", "page_of_the_file", "cut_in_points_x0_y0_x1_y1",
                         "dots_an_inch", "lines_kept", "first_line_kept", "last_line_kept",
                         "words_under_the_highlight"])
        writer.writerow(["crop1.png", PDF, PAGE, " ".join(f"{x:.1f}" for x in bounds),
                         DPI, len(lines), line_text[0], line_text[-1], REFERRAL])
    print(f"make_pages: crop1.png {image.size}, {len(lines)} lines")


if __name__ == "__main__":
    main()
