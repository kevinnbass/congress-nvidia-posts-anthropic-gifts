#!/usr/bin/env python3
"""Draws figure.png (3000 wide) from figure_record.tsv only, with Pillow and the fonts in fonts/. Writes elements.tsv (every
text and mark drawn, with its record ids) and render_log.tsv (what each draw call put on the canvas, bar lengths in pixels).
Usage: python3 -I -B build/draw.py --record <figure_record.tsv> --fonts fonts --out <folder>. Writes only into <folder>; removes nothing."""
import argparse, csv, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--record", required=True)
ap.add_argument("--fonts", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
HERE = Path(a.out); HERE.mkdir(parents=True, exist_ok=True)
with open(a.record, newline="", encoding="utf-8") as fh:
    R = {r["id"]: r["value"] for r in csv.DictReader(fh, delimiter="\t")}

FD = Path(a.fonts)
_fc = {}
def F(name, size):
    key = (name, size)
    if key not in _fc:
        p = {"reg": FD / "Inter-Regular.otf", "semi": FD / "Inter-SemiBold.otf", "bold": FD / "Inter-Bold.otf",
             "serif": FD / "NotoSerif-Bold.ttf"}[name]
        _fc[key] = ImageFont.truetype(str(p), size)
    return _fc[key]

PAPER = "#FAF8F5"; INK = "#1B1B1B"; GRAY = "#5A5A5A"; LIGHT = "#D9D4CE"; FAINT = "#ECE8E3"; KICK = "#5B3FC4"
COL = {"Senate": "#6a4ce2", "House": "#c98a00"}
W = 3000; M = 110
X0 = 1230; X1 = 1990; SCALE_MAX = 1400000.0; PXD = (X1 - X0) / SCALE_MAX
NOFM_R = 2330; TR0 = 2390; TR1 = 2700; PTS_R = W - M
RH = 72

elements, renders = [], []
def el(eid, kind, text, recids):
    elements.append([eid, kind, text, recids])

img = Image.new("RGB", (W, 7000), PAPER); d = ImageDraw.Draw(img)

def text(eid, xy, s, font, fill=INK, kind=None, rec=None, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)
    renders.append([eid, "text", s, int(xy[0]), int(xy[1]), anchor])
    if kind:
        el(eid, kind, s, rec or eid)
    return d.textbbox(xy, s, font=font, anchor=anchor)

def wrap(s, font, width):
    words = s.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def wrapped(eid, x, y, s, font, width, lh, fill=INK, kind=None, rec=None):
    lines = wrap(s, font, width)
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    renders.append([eid, "text", s, x, y, f"lines={len(lines)}"])
    if kind:
        el(eid, kind, s, rec or eid)
    return y + len(lines) * lh

y = 96
text("F.kicker", (M, y), R["F.kicker"], F("semi", 40), KICK, "kicker"); y += 76
d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 46
y = wrapped("H.headline", M, y, R["H.headline"], F("serif", 104), W - 2 * M, 132, kind="headline", rec="H.headline;T.over_1m"); y += 24
y = wrapped("F.subtitle", M, y, R["F.subtitle"], F("reg", 46), W - 2 * M, 62, GRAY, kind="subtitle", rec="F.subtitle;T.senate_over_1m;T.count.Senate;T.count.House"); y += 50

# strip: the two chamber lines and the above-the-line count
colw = (W - 2 * M - 2 * 80) // 3; ybot = y
for i, (num, cap, ch) in enumerate([("F.strip_senate_num", "F.strip_senate_cap", "Senate"), ("F.strip_house_num", "F.strip_house_cap", "House")]):
    x = M + i * (colw + 80)
    d.rectangle([x, y, x + colw, y + 12], fill=COL[ch])
    text(num, (x, y + 34), R[num], F("serif", 100), kind="strip number", rec=f"{num};CH.{ch}.with;CH.{ch}.members")
    yy = wrapped(cap, x, y + 172, R[cap], F("reg", 40), colw, 52, GRAY, kind="strip caption"); ybot = max(ybot, yy)
x = M + 2 * (colw + 80)
d.rectangle([x, y, x + colw, y + 12], fill=INK)
yy = wrapped("F.strip_above", x, y + 40, R["F.strip_above"], F("semi", 42), colw, 56, kind="strip line", rec="F.strip_above;T.above.Senate;T.above.House;T.count.Senate;T.count.House")
ybot = max(ybot, yy); y = ybot + 44
d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 40

# legend
x = M
for ch, eid in (("Senate", "F.leg_senate"), ("House", "F.leg_house")):
    d.rounded_rectangle([x, y + 8, x + 64, y + 44], radius=6, fill=COL[ch])
    b = text(eid, (x + 80, y), R[eid], F("semi", 40), kind="legend"); x = b[2] + 70
# track glyph
tx = x; d.line([(tx, y + 26), (tx + 150, y + 26)], fill=LIGHT, width=6)
d.line([(tx + 90, y + 6), (tx + 90, y + 46)], fill=INK, width=5)
d.ellipse([tx + 32, y + 12, tx + 60, y + 40], fill=GRAY)
text("F.leg_track", (tx + 176, y), R["F.leg_track"], F("semi", 40), kind="legend"); y += 62
text("F.leg_scale", (M, y), R["F.leg_scale"], F("reg", 36), GRAY, kind="legend"); y += 78

# column heads and axis
text("F.col_dollars", (X0, y + 48), R["F.col_dollars"], F("semi", 38), GRAY, kind="column head")
def head_right(eid, xr, width):
    lines = wrap(R[eid], F("semi", 38), width)
    for j, ln in enumerate(lines):
        d.text((xr, y + j * 48 + (2 - len(lines)) * 48), ln, font=F("semi", 38), fill=GRAY, anchor="ra")
    renders.append([eid, "text", R[eid], xr, y, f"lines={len(lines)}"]); el(eid, "column head", R[eid], eid)
head_right("F.col_nofm", NOFM_R, 300)
head_right("F.col_share", PTS_R, 380)
y += 108
ticks = [k for k in R if k.startswith("AX.")]
for k in ticks:
    v = int(k[3:]); xx = X0 + v * PXD
    text(k, (xx, y), R[k], F("reg", 30), GRAY, kind="axis tick", anchor="ma")
y += 50
top = y
n = sum(1 for k in R if k.endswith(".rank") and k.startswith("C"))
for k in ticks:
    v = int(k[3:]); xx = X0 + v * PXD
    col, wd = (LIGHT, 4) if v == 0 else (FAINT, 3)
    if v == 1000000:
        col, wd = (GRAY, 4)
    d.line([(xx, top - 6), (xx, top + n * RH)], fill=col, width=wd)

for i in range(1, n + 1):
    c = f"C{i:02d}"; ry = top + (i - 1) * RH; cy = ry + RH // 2; ch = R[f"{c}.chamber"]
    if i > 1:
        d.line([(M, ry), (X0 - 20, ry)], fill=FAINT, width=2); d.line([(NOFM_R - 200, ry), (W - M, ry)], fill=FAINT, width=2)
    text(f"{c}.rank", (M + 60, cy), R[f"{c}.rank"], F("semi", 34), GRAY, kind="rank", anchor="rm")
    name = R[f"{c}.name"] + (" " + R[f"{c}.mark"] if f"{c}.mark" in R else "")
    rec = f"{c}.name" + (f";{c}.mark" if f"{c}.mark" in R else "")
    fnt = F("semi", 38)
    if d.textlength(name, font=fnt) <= X0 - 40 - (M + 80):
        text(f"{c}.name", (M + 80, cy), name, fnt, kind="committee name", rec=rec, anchor="lm")
    else:
        f2 = F("semi", 30); lines = wrap(name, f2, X0 - 40 - (M + 80))
        assert len(lines) == 2, lines
        for j, ln in enumerate(lines):
            d.text((M + 80, cy - 17 + j * 34), ln, font=f2, fill=INK, anchor="lm")
        renders.append([f"{c}.name", "text", name, M + 80, cy, "lines=2"]); el(f"{c}.name", "committee name", name, rec)
    blen = float(R[f"{c}.dollars"]) * PXD
    d.rounded_rectangle([X0, cy - 18, X0 + blen, cy + 18], radius=4, fill=COL[ch])
    renders.append([f"{c}.bar", "bar", R[f"{c}.dollars"], X0, cy, f"len_px={blen:.2f}"])
    el(f"{c}.bar", "bar", R[f"{c}.dollars"], f"{c}.dollars;{c}.chamber")
    lb = d.textbbox((X0 + blen + 14, cy), R[f"{c}.dollars_label"], font=F("semi", 34), anchor="lm")
    d.rectangle([lb[0] - 6, lb[1] - 6, lb[2] + 6, lb[3] + 6], fill=PAPER)
    text(f"{c}.dollars_label", (X0 + blen + 14, cy), R[f"{c}.dollars_label"], F("semi", 34), kind="bar label", anchor="lm")
    text(f"{c}.nofm", (NOFM_R, cy), R[f"{c}.nofm"], F("bold", 38), kind="N of M", rec=f"{c}.nofm;{c}.with;{c}.members", anchor="rm")
    d.line([(TR0, cy), (TR1, cy)], fill=LIGHT, width=6)
    lx = TR0 + float(R[f"{c}.line"]) / 100 * (TR1 - TR0)
    px = TR0 + float(R[f"{c}.pct"]) / 100 * (TR1 - TR0)
    d.ellipse([px - 15, cy - 15, px + 15, cy + 15], fill=COL[ch], outline=PAPER, width=3)
    renders.append([f"{c}.dot", "dot", R[f"{c}.pct"], int(px), cy, ch]); el(f"{c}.dot", "share dot", R[f"{c}.pct"], f"{c}.pct;{c}.with;{c}.members")
    d.line([(lx, cy - 20), (lx, cy + 20)], fill=INK, width=5)
    renders.append([f"{c}.tick", "tick", R[f"{c}.line"], int(lx), cy, ch]); el(f"{c}.tick", "chamber line tick", R[f"{c}.line"], f"{c}.line;CH.{ch}.pct")
    text(f"{c}.points", (PTS_R, cy), R[f"{c}.points"], F("semi", 32), kind="points", rec=f"{c}.points;{c}.pct;{c}.line", anchor="rm")
y = top + n * RH + 10
text("F.million", (X0 + 1000000 * PXD, y), R["F.million"], F("bold", 34), INK, kind="axis line label", anchor="ma")
y += 80
d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 36
for k in ("F.intel_note", "F.apart_line", "F.uncounted_line"):
    y = wrapped(k, M, y, R[k], F("reg", 36), W - 2 * M, 48, GRAY, kind="foot note") + 10
y += 16
for k in ("FOOT.1", "FOOT.2", "FOOT.3", "FOOT.4"):
    y = wrapped(k, M, y, R[k], F("semi", 38), W - 2 * M, 50, INK, kind="foot") + 6
y += 14
y = wrapped("F.source", M, y, R["F.source"], F("reg", 34), W - 2 * M, 46, GRAY, kind="source line")
H = y + 90
fig = img.crop((0, 0, W, H))

def save(im, path):
    tmp = str(path) + ".new.png"; im.save(tmp, "PNG"); os.replace(tmp, path)
save(fig, HERE / "figure.png")
for fn, hdr, data in (("elements.tsv", ["element_id", "kind", "text", "record_ids"], elements),
                      ("render_log.tsv", ["element_id", "kind", "text", "x", "y", "extra"], renders)):
    with open(HERE / (fn + ".new"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, delimiter="\t", lineterminator="\n"); wr.writerow(hdr); wr.writerows(data)
    os.replace(HERE / (fn + ".new"), HERE / fn)
print(f"figure {W}x{H}; elements {len(elements)}; renders {len(renders)}")
