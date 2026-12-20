#!/usr/bin/env python3
"""Rebuild the Nvidia timeline from three SEC PDFs, the supplied fonts and card.json.

Run python3 -I -B build/make_card.py from the entry. Add --previews for smaller PNGs.

In card.json a text row gives an id, type style, x position, first baseline, words,
source keys, and optionally a phrase to emphasize and a right alignment.
A rule gives an id, x, y, width, height, color and source keys. Units are pixels.
PDF rectangles are measured from the top left of the saved page, in points.
"""

import argparse
from functools import lru_cache
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
read_filing = run_path(str(BUILD / "read_filing.py"))["read_filing"]
DPI = 720
LOOK = {
    "paper": "#faf9f5", "ink": "#141413", "secondary": "#4a4843",
    "muted": "#77736a", "rule": "#e1dcd0", "mat": "#eeebe2",
    "accent": "#c96442", "accent_text": "#9a3e20",
    "types": {
        # family, size, weight, optical size, baseline step, color, tracking
        "kicker":   ("inter",       72, 650, 18,  90, "muted",       7),
        "headline": ("newsreader", 160, 650, 48, 164, "ink",         0),
        "outcome":  ("newsreader", 160, 650, 48, 164, "accent_text", 0),
        "date":     ("inter",       84, 700, 22, 100, "ink",         0),
        "credit":   ("inter",       78, 500, 22,  92, "secondary",   0),
        "quote":    ("inter",      102, 480, 22, 114, "ink",         0),
        "sales":    ("inter",       79, 480, 32,  94, "ink",         0),
        "body":     ("inter",       90, 450, 22, 104, "ink",         0),
        "amount":   ("newsreader", 205, 650, 48, 220, "ink",         0),
        "label":    ("inter",       81, 600, 22,  95, "secondary",   0),
        "period":   ("inter",       82, 700, 22,  96, "ink",         0),
        "summary":  ("inter",       96, 480, 22, 108, "ink",         0),
        "limit":    ("inter",       78, 650, 22,  94, "ink",         0),
    },
}
ELEMENT_COLUMNS = ("id", "kind", "text", "source", "x", "y", "width", "height", "style")
CROP_COLUMNS = ("crop", "file", "sha256", "page", "dpi", "box_pt", "lines",
                "sentence", "highlights", "detail", "detail_box_pt")


def table(path, columns, rows):
    # A literal tab separates fields. Quotation marks are part of the evidence.
    lines = ["\t".join(columns)]
    for row in rows:
        fields = [str(v) for v in row]
        if len(fields) != len(columns) or any(c in v for v in fields for c in "\t\n\r"):
            raise ValueError(f"Invalid fields in {path.name} for {fields[0]}")
        lines.append("\t".join(fields))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


@lru_cache(maxsize=None)
def font_for(role, strong=False):
    family, size, weight, optical, *_ = LOOK["types"][role]
    face = ImageFont.truetype(BUILD / "fonts" / (family + ".woff2"), size)
    axes = {"weight": 700 if strong else weight, "optical size": optical}
    names = [ax["name"].decode().lower() for ax in face.get_variation_axes()]
    face.set_variation_by_axes([axes[name] for name in names])
    return face


def normalized(s):
    # The PDF's text layer uses ligatures for ff and fi.
    return unicodedata.normalize("NFKC", s)


def find_span(words, phrase):
    parts = phrase.split()
    tokens = [word[0] for word in words]
    starts = [i for i in range(len(tokens)) if tokens[i:i + len(parts)] == parts]
    if len(starts) != 1:
        raise ValueError(f"Expected one occurrence of {phrase!r}, found {len(starts)}")
    return words[starts[0]:starts[0] + len(parts)]


def point_box(pixel_box):
    return [round(v * 72 / DPI, 3) for v in pixel_box]


def prepare_crop(item):
    """Extract the sentence in place and a single unbroken detail from the same pixels."""
    path = ROOT / item["file"]
    data = read_filing(path)
    if sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"Expected the specified copy of {item['file']}")
    page = str(item["page"])
    pages = ["-f", page, "-l", page]
    xml = subprocess.check_output(["pdftotext", *pages, "-bbox-layout", "-enc", "UTF-8", "-", "-"],
                                  input=data)
    lines = ET.fromstring(xml).findall(".//{*}line")
    words = [(normalized(w.text), i, float(w.get("xMin")), float(w.get("xMax")))
             for i, line in enumerate(lines) for w in line.findall("{*}word")]
    sentence = find_span(words, item["sentence"])
    first, last = sentence[0][1], sentence[-1][1]
    visible = [w for w in words if first <= w[1] <= last]
    line_text = [" ".join(w[0] for w in visible if w[1] == n) for n in range(first, last + 1)]
    scale = DPI / 72
    # Each source sets its lines 10.8 points apart. Choose the whitespace
    # between baselines so neither the prior nor the next line enters a cut.
    def top(n):
        return round((float(lines[n].get("yMin")) + item["top_offset"]) * scale)

    def segment(span, pad):
        n = span[0][1]
        if span[-1][1] != n:
            raise ValueError("A magnified phrase must fit on one original line.")
        return [round((span[0][2] - pad) * scale), top(n),
                round((span[-1][3] + pad) * scale), top(n + 1)]

    rect = [round((min(w[2] for w in visible) - 2) * scale), top(first),
            round((max(w[3] for w in visible) + 2) * scale), top(last + 1)]
    left, upper, right, lower = rect
    raster = subprocess.check_output([
        "pdftoppm", *pages, "-singlefile", "-r", str(DPI), "-x", str(left),
        "-y", str(upper), "-W", str(right - left), "-H", str(lower - upper),
        "-png", "-",
    ], input=data)
    ink = Image.open(BytesIO(raster)).convert("RGB")
    if ink.size != (right - left, lower - upper):
        raise ValueError("The PDF region extends beyond its page.")

    def local(bounds):
        return (bounds[0] - left, bounds[1] - upper, bounds[2] - left, bounds[3] - upper)

    # Multiplication preserves black glyphs. A light wash follows the sentence
    # alone. A stronger tint identifies the change of tense and July's noun.
    mask = Image.new("RGB", ink.size, "white")
    for n in range(first, last + 1):
        band = segment([w for w in sentence if w[1] == n], 0.7)
        mask.paste(ImageColor.getrgb(LOOK["paper"]), local(band))
    tint = tuple(round(0.56 * 255 + 0.44 * c) for c in ImageColor.getrgb(LOOK["accent"]))
    marks = []
    for phrase in item["emphasis"]:
        box = segment(find_span(sentence, phrase), 0.9)
        mask.paste(tint, local(box))
        marks.append({"text": phrase, "box_pt": point_box(box)})
    marked = ImageChops.multiply(ink, mask)
    detail = segment(find_span(sentence, item["detail"]), 1.1)
    row = (item["crop"], item["file"], item["sha256"], page, DPI, json.dumps(point_box(rect)),
           json.dumps(line_text, ensure_ascii=False), item["sentence"],
           json.dumps(marks, ensure_ascii=False), item["detail"], json.dumps(point_box(detail)))
    return marked, row, local(detail), marks, rect


def unite(boxes):
    return (min(r[0] for r in boxes), min(r[1] for r in boxes),
            max(r[2] for r in boxes), max(r[3] for r in boxes))


class Card:
    def __init__(self, spec):
        self.spec = spec
        self.image = Image.new("RGB", tuple(spec["size"]), LOOK["paper"])
        self.draw = ImageDraw.Draw(self.image)
        self.elements = {}
        self.occupied = {}
        self.svg = []
        self.regions = []
        self.images = {}

    def element(self, name, kind, text, source, rect, style, *, overlay=False):
        if name in self.elements or not set(source.split()) <= set(self.spec["sources"]):
            raise ValueError(f"Duplicate id or unknown source for {name}")
        x, y, x2, y2 = rect
        if not (0 <= x < x2 <= self.image.width and 0 <= y < y2 <= self.image.height):
            raise ValueError(f"{name} is outside the card: {rect}")
        if not overlay:
            for other, (ox, oy, ex, ey) in self.occupied.items():
                if ox < x2 and x < ex and oy < y2 and y < ey:
                    raise ValueError(f"{name} overlaps {other}")
            self.occupied[name] = rect
        self.elements[name] = (name, kind, text, source, x, y, x2 - x, y2 - y, style)

    def rule(self, name, x, y, w, h, color, sources):
        bounds = (x, y, x + w, y + h)
        self.element(name, "rule", "", sources, bounds, color)
        self.image.paste(LOOK[color], bounds)
        self.svg.append(f'<rect id="{name}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{LOOK[color]}"/>')

    def text(self, name, role, x, baseline, value, sources, emphasis="", align="left"):
        family, px, weight, optical, step, color, tracking = LOOK["types"][role]
        if emphasis and (value.count(emphasis) != 1 or "\n" in emphasis):
            raise ValueError(f"Ambiguous emphasis in {name}")
        boxes, strong_boxes = [], []
        label = " ".join(value.splitlines())
        self.svg.append(f'<g id="{name}" aria-label="{escape(label)}">')
        for i, line in enumerate(value.splitlines()):
            y = baseline + step * i
            runs = [(line, False)]
            if emphasis and emphasis in line:
                a, b = line.split(emphasis)
                runs = [(a, False), (emphasis, True), (b, False)]
            if tracking:
                runs = [(ch, False) for ch in line]
            lengths = [round(font_for(role, b).getlength(s)) for s, b in runs]
            width = sum(lengths) + max(0, len(lengths) - 1) * tracking
            cursor = x - width if align == "right" else x
            if cursor < 125 or cursor + width > self.image.width - 125:
                raise ValueError(f"Too wide for the margin: {name} {line} at {cursor}, width {width}")
            spans = []
            for (piece, strong), length in zip(runs, lengths):
                if not piece:
                    continue
                face = font_for(role, strong)
                fill = LOOK["accent_text" if strong else color]
                self.draw.text((cursor, y), piece, font=face, anchor="ls", fill=fill)
                if piece.strip():
                    box = self.draw.textbbox((cursor, y), piece, font=face, anchor="ls")
                    boxes.append(box)
                    if strong:
                        strong_boxes.append(box)
                spans.append(f'<tspan x="{cursor}" textLength="{length}" lengthAdjust="spacingAndGlyphs"'
                             f' fill="{fill}" font-weight="{700 if strong else weight}">{escape(piece, quote=False)}</tspan>')
                cursor += length + tracking
            if tracking:
                spans = [f'<tspan fill="{LOOK[color]}" font-weight="{weight}" textLength="{width}" '
                         f'lengthAdjust="spacing">{escape(line, quote=False)}</tspan>']
            start = x - width if align == "right" else x
            self.svg.append(f'<text x="{start}" y="{y}" font-size="{px}" font-family="{family}" '
                            f'style="font-variation-settings: \'opsz\' {optical}">{"".join(spans)}</text>')
        self.svg.append("</g>")
        self.element(name, "text", label, sources, unite(boxes), role)
        if emphasis:
            self.element(name + ".emphasis", "emphasis", emphasis, sources,
                         unite(strong_boxes), "accent_text", overlay=True)

    def crop(self, item):
        image, row, detail, marks, page_box = prepare_crop(item)
        self.regions.append(row)
        self.images[item["crop"]] = image
        key = item["id"]
        source = item["source"]

        def place(kind, x, y, src_box, scale, description):
            view = image.crop(src_box)
            width, height = (round(v * scale) for v in view.size)
            bounds = (x, y, x + width, y + height)
            name = key + "." + kind
            self.element(name, kind, description, source, bounds, item["crop"])
            self.image.paste(view.resize((width, height), Image.Resampling.LANCZOS), (x, y))
            self.svg.append(
                f'<a href="{item["crop"]}"><svg id="{name}" x="{x}" y="{y}" width="{width}" height="{height}" '
                f'viewBox="{src_box[0]} {src_box[1]} {view.width} {view.height}" preserveAspectRatio="none" '
                f'overflow="hidden"><title>{escape(description)}</title>'
                f'<image href="{item["crop"]}" width="{image.width}" height="{image.height}"/></svg></a>'
            )
            for i, mark in enumerate(marks, 1):
                px = [round(v * DPI / 72) - page_box[j % 2] - src_box[j % 2]
                      for j, v in enumerate(mark["box_pt"])]
                if px[0] < 0 or px[1] < 0 or px[2] > view.width or px[3] > view.height:
                    continue
                area = tuple((x, y)[j % 2] + round(v * scale) for j, v in enumerate(px))
                group = name if kind == "detail" else key
                self.element(f"{group}.mark.{i}", "highlight", mark["text"], source,
                             area, "accent at 44%", overlay=True)

        place("crop", 135, item["full_y"], (0, 0, image.width, image.height),
              2730 / image.width, item["sentence"])
        place("detail", 1480, item["detail_y"], detail, 1, item["detail"])

    def html(self):
        width, height = self.image.size
        title = " ".join(self.elements[name][2] for name in ("title.warning", "title.change"))
        return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<style>
@font-face {{font-family: inter; font-weight: 100 900; src: url("build/fonts/inter.woff2") format("woff2")}}
@font-face {{font-family: newsreader; font-weight: 200 800; src: url("build/fonts/newsreader.woff2") format("woff2")}}
body {{margin:0; background:{LOOK["paper"]}}}
body > svg {{display:block; width:100%; max-width:{width}px; margin:auto; height:auto}}
text {{font-optical-sizing:none; white-space:pre}}
</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<rect width="{width}" height="{height}" fill="{LOOK['paper']}"/>
{chr(10).join(self.svg)}
</svg>
</html>
"""

    def build(self):
        if self.image.height > 1.25 * self.image.width:
            raise ValueError("Figure exceeds the 5:4 height-to-width limit.")
        for row in self.spec["rules"]:
            self.rule(*row)
        for row in self.spec["text"]:
            self.text(*row)
        for crop in self.spec["crops"]:
            self.crop(crop)

    def write(self, previews):
        for filename, image in self.images.items():
            image.save(ROOT / filename)
        table(ROOT / "record" / "crops.tsv", CROP_COLUMNS, self.regions)
        table(ROOT / "elements.tsv", ELEMENT_COLUMNS,
              sorted(self.elements.values(), key=lambda r: (r[5], r[4], r[0])))
        (ROOT / "figure.html").write_text(self.html(), encoding="utf-8")
        self.image.save(ROOT / "figure.png")
        if previews:
            for width in (390, 430, 1200):
                height = min(round(width * self.image.height / self.image.width), width * 5 // 4)
                self.image.resize((width, height), Image.Resampling.LANCZOS).save(
                    ROOT / f"figure_{width}.png")
        print(f"figure.png {self.image.width} × {self.image.height}, "
              f"{len(self.elements)} elements, {len(self.regions)} PDF passages")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previews", action="store_true",
                        help="Also write figure_390.png, figure_430.png and figure_1200.png.")
    args = parser.parse_args()
    card = Card(json.loads((BUILD / "card.json").read_text(encoding="utf-8")))
    card.build()
    card.write(args.previews)


if __name__ == "__main__":
    main()
