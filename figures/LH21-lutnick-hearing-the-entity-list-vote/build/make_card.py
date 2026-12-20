#!/usr/bin/env python3
"""Draw the Entity List voting rules from the Federal Register, fonts and card.json.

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
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
DPI = 720
LOOK = {
    "paper": "#faf9f5", "ink": "#141413", "secondary": "#4a4843",
    "muted": "#77736a", "rule": "#e1dcd0", "mat": "#eeebe2",
    "accent": "#c96442", "accent_text": "#9a3e20",
    "types": {
        # family, size, weight, optical size, baseline step, color, tracking
        "kicker":   ("inter",       74, 650, 18,  90, "muted",       7),
        "headline": ("newsreader", 170, 650, 48, 188, "ink",         0),
        "outcome":  ("newsreader", 170, 650, 48, 188, "accent_text", 0),
        "intro":    ("inter",      108, 600, 22, 124, "ink",         0),
        "credit":   ("inter",       78, 520, 22,  92, "secondary",   0),
        "body":     ("inter",      100, 480, 22, 116, "ink",         0),
        "amount":   ("newsreader", 275, 650, 48, 287, "ink",         0),
        "label":    ("inter",      114, 550, 22, 125, "ink",         0),
        "country":  ("inter",       99, 640, 22, 113, "ink",         0),
        "entity":   ("inter",       99, 480, 22, 113, "secondary",   0),
        "foot":     ("inter",       92, 480, 22, 108, "secondary",   0),
        "limit":    ("inter",       87, 680, 22, 105, "ink",         0),
    },
}
ELEMENT_COLUMNS = ("element_id", "part", "id", "kind", "text", "source", "x", "y", "width",
                   "height", "style", "rests_on")
CROP_COLUMNS = ("crop", "file", "sha256", "page", "dpi", "box_pt", "lines", "sentence",
                "highlights", "rests_on")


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


def span(words, phrase):
    tokens = [w[0].rstrip(".") for w in words]
    want = [v.rstrip(".") for v in phrase.split()]
    hits = [i for i in range(len(tokens)) if tokens[i:i+len(want)] == want]
    if len(hits) != 1:
        raise ValueError(f"Expected one occurrence of {phrase!r}, found {len(hits)}")
    return words[hits[0]:hits[0]+len(want)]


def cited(keys):
    return "; ".join(keys.split())


def prepare_crop(item):
    """Preserve the whole committee paragraph and mark the two voting phrases."""
    path = ROOT / item["file"]
    if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Expected the specified copy of {item['file']}")
    page = str(item["page"])
    pages = ["-f", page, "-l", page]
    xml = subprocess.check_output(["pdftotext", *pages, "-bbox-layout", "-enc", "UTF-8", path, "-"])
    x1, y1, x2, y2 = item["box_pt"]
    cells = []
    lines = []
    for line in ET.fromstring(xml).findall(".//{*}line"):
        selected = []
        for node in line.findall("{*}word"):
            x, y, right, bottom = [float(node.get(k)) for k in ("xMin","yMin","xMax","yMax")]
            if x1 <= x and right <= x2 and y1 <= y and bottom <= y2:
                selected.append((normalized(node.text), len(lines), x, y, right, bottom))
        if selected:
            lines.append(" ".join(w[0] for w in selected))
            cells.extend(selected)
    sentence = span(cells, item["sentence"])
    if not " ".join(lines).endswith(item["sentence"]):
        raise ValueError("The region must include the complete voting sentence.")
    scale = DPI / 72
    left, upper, right, lower = [round(v * scale) for v in item["box_pt"]]
    raster = subprocess.check_output([
        "pdftoppm", *pages, "-singlefile", "-r", str(DPI), "-x", str(left),
        "-y", str(upper), "-W", str(right-left), "-H", str(lower-upper), "-png", path,
    ])
    ink = Image.open(BytesIO(raster)).convert("RGB")
    if ink.size != (right-left, lower-upper):
        raise ValueError("The PDF region extends beyond its page.")
    # A multiply blend keeps the original black ink and changes the paper.
    mask = Image.new("RGB", ink.size, "white")
    tint = tuple(round(.56 * 255 + .44 * c) for c in ImageColor.getrgb(LOOK["accent"]))
    marks = []
    for phrase in item["emphasis"]:
        part = span(sentence, phrase)
        if part[0][1] != part[-1][1]:
            raise ValueError("The marked phrase must occupy one line.")
        coords = (part[0][2] - 1, part[0][3] - .3, part[-1][4] + 1, part[-1][5] + .5)
        pixels = [round(v * scale) for v in coords]
        local = tuple(n - (left, upper)[i % 2] for i, n in enumerate(pixels))
        if min(local) < 0 or local[2] > ink.width or local[3] > ink.height:
            raise ValueError("The highlighted words extend beyond the source crop.")
        mask.paste(tint, local)
        marks.append({"text": phrase, "box_pt": [round(v / scale, 3) for v in pixels]})
    row = (item["crop"], item["file"], item["sha256"], page, DPI, json.dumps(item["box_pt"]),
           json.dumps(lines, ensure_ascii=False), item["sentence"], json.dumps(marks, ensure_ascii=False),
           cited(item["source"]))
    return ImageChops.multiply(ink, mask), row, marks, " ".join(lines)


def named_entries(path):
    """Read the destination and primary name of each addition on page two."""
    raw = subprocess.check_output([
        "pdftotext", "-layout", "-f", "2", "-l", "2", "-x", "37", "-y", "201",
        "-W", "176", "-H", "275", "-r", "72", "-enc", "UTF-8", path, "-"
    ]).decode()
    listing = raw.split("the Entity List:", 1)[1].split("Savings Clause", 1)[0]
    names = []
    destination = ""
    for line in listing.splitlines():
        s = normalized(line.strip())
        if s in ("Malaysia", "Singapore", "Thailand"):
            destination = s
        elif s.startswith("•"):
            names.append([destination, s.removeprefix("•").strip()])
        elif s and s != "and":
            names[-1][1] += " " + s
    return [(place, name.removesuffix(" and").rstrip(";")) for place, name in names]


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
        image, row, marks, description = prepare_crop(item)
        self.regions.append(row)
        self.images[item["crop"]] = image
        key = item["id"]
        source = item["source"]
        name = key + ".crop"
        x, y, width = item["x"], item["y"], item["width"]
        height = round(width * image.height / image.width)
        bounds = (x, y, x + width, y + height)
        self.element(name, "crop", description, source, bounds, item["crop"])
        self.image.paste(image.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        self.svg.append(
            f'<a href="{item["crop"]}"><image id="{name}" x="{x}" y="{y}" width="{width}" '
            f'height="{height}" href="{item["crop"]}" preserveAspectRatio="none">'
            f'<title>{escape(description)}</title></image></a>'
        )
        for i, mark in enumerate(marks, 1):
            rel = [v - item["box_pt"][j % 2] for j, v in enumerate(mark["box_pt"])]
            area = tuple((x, y)[j % 2] + round(v * DPI / 72 * (width, height)[j % 2] / image.size[j % 2])
                         for j, v in enumerate(rel))
            self.element(f"{key}.mark.{i}", "highlight", mark["text"], "FR.vote FR.threshold",
                         area, "accent at 44%", overlay=True)

    def html(self):
        width, height = self.image.size
        title = " ".join(self.elements[name][2] for name in ("title.add", "title.change"))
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
        entries = named_entries(ROOT / self.spec["crops"][0]["file"])
        named = [(place, name) for place, name in entries if "Megaspeed" in name]
        values = {r[0]:r[4] for r in self.spec["text"]}
        displayed = [(values[f"case.{i}.destination"], values[f"case.{i}.name"])
                     for i in range(1, len(named)+1)]
        if displayed != named or values["case.number"] != f"{len(named)} of {len(entries)}":
            raise ValueError("The printed entries do not agree with the published list.")

    def write(self, previews):
        for filename, image in self.images.items():
            image.save(ROOT / filename)
        table(ROOT / "record" / "crops.tsv", CROP_COLUMNS, self.regions)
        table(ROOT / "elements.tsv", ELEMENT_COLUMNS,
              [(r[0], r[1], *r, cited(r[3]))
               for r in sorted(self.elements.values(), key=lambda r: (r[5], r[4], r[0]))])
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
