#!/usr/bin/env python3
"""Draws figure.png (3000 wide) from record.tsv only, with Pillow and the fonts in build/fonts/.
Writes out/elements.tsv (every text, number and mark with its record ids) and out/render_log.tsv (what the draw calls
logged: positions, tile fill, bar pixel lengths). Never removes or overwrites anything (refuses existing files).
Usage: python3 -I -B build/build.py [--record FILE] [--outdir DIR]   (defaults: out/record.tsv, out/ in this folder)"""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent   # this folder
_ARGS = sys.argv[1:]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--record', '--outdir') for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --record FILE and --outdir DIR)')
_a = sys.argv[1:]
REC = Path(_a[_a.index("--record") + 1]) if "--record" in _a else ROOT / "out" / "record.tsv"
OUT = Path(_a[_a.index("--outdir") + 1]) if "--outdir" in _a else ROOT / "out"
OUT.mkdir(parents=True, exist_ok=True)
with open(REC, newline="", encoding="utf-8") as fh:
    R = {r["id"]: r["value"] for r in csv.DictReader(fh, delimiter="\t")}

FD = str(ROOT / "build" / "fonts") + "/"
_fc = {}
def F(name, size):
    if (name, size) not in _fc:
        p = {"reg": FD + "Inter-Regular.otf", "semi": FD + "Inter-SemiBold.otf", "bold": FD + "Inter-Bold.otf",
             "serif": FD + "NotoSerif-Bold.ttf"}[name]
        _fc[(name, size)] = ImageFont.truetype(p, size)
    return _fc[(name, size)]

PAPER = "#FAF8F5"; INK = "#1B1B1B"; GRAY = "#5A5A5A"; MUTE = "#8A857D"; LIGHT = "#D9D4CE"; FAINT = "#ECE8E3"
HOUSE = "#c98a00"; TINT = "#F7ECD4"; DARK = "#7A5300"; KICK = "#7A5300"
W = 3000; M = 110; COLS = 5; GAP = 30
TW = (W - 2 * M - (COLS - 1) * GAP) // COLS; TH = 280; PAD = 26

elements, renders = [], []
def el(eid, kind, text, recids):
    assert all(e[0] != eid for e in elements), eid
    elements.append([eid, kind, text, recids])

img = Image.new("RGB", (W, 6000), PAPER); d = ImageDraw.Draw(img)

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

def dashed_rect(x0, y0, x1, y1, color, width=3, dash=14, gap=10):
    for (a, b, horiz, fixed) in ((x0, x1, True, y0), (x0, x1, True, y1), (y0, y1, False, x0), (y0, y1, False, x1)):
        p = a
        while p < b:
            q = min(p + dash, b)
            d.line([(p, fixed), (q, fixed)] if horiz else [(fixed, p), (fixed, q)], fill=color, width=width)
            p = q + gap

# --- head
y = 96
text("F.kicker", (M, y), R["F.kicker"], F("semi", 40), KICK, "kicker"); y += 76
d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 46
y = wrapped("H.headline", M, y, R["H.headline"], F("serif", 104), W - 2 * M, 132, kind="headline", rec="H.headline;T.with;T.members"); y += 24
y = wrapped("F.subtitle", M, y, R["F.subtitle"], F("reg", 46), W - 2 * M, 62, GRAY, kind="subtitle"); y += 56

# --- strip: four columns
SC = 4; sg = 70; scw = (W - 2 * M - (SC - 1) * sg) // SC; ybot = y
cols = [("F.s1_num", "F.s1_cap", HOUSE, "F.s1_num;T.nofm;T.with;T.members", "F.s1_cap;T.pct"),
        ("F.s2_num", "F.s2_cap", INK, "F.s2_num;CH.nofm;CH.with;CH.members", "F.s2_cap;CH.pct;T.atshare;T.members"),
        ("F.s3_num", "F.s3_cap", HOUSE, "F.s3_num;T.dollars_label;T.dollars", "F.s3_cap;T.members")]
for i, (num, cap, colr, rn, rc) in enumerate(cols):
    x = M + i * (scw + sg)
    d.rectangle([x, y, x + scw, y + 12], fill=colr)
    text(num, (x, y + 34), R[num], F("serif", 96), kind="strip number", rec=rn)
    ybot = max(ybot, wrapped(cap, x, y + 168, R[cap], F("reg", 38), scw, 50, GRAY, kind="strip caption", rec=rc))
x = M + 3 * (scw + sg)
d.rectangle([x, y, x + scw, y + 12], fill=INK)
assert max(d.textlength(R[k], font=F("semi", 42)) for k in ("F.s4_d", "F.s4_r")) <= scw
text("F.s4_d", (x, y + 44), R["F.s4_d"], F("semi", 42), kind="strip party line", rec="F.s4_d;P.D.with;P.D.n;P.D.label;P.D.usd")
text("F.s4_r", (x, y + 104), R["F.s4_r"], F("semi", 42), kind="strip party line", rec="F.s4_r;P.R.with;P.R.n;P.R.label;P.R.usd")
ybot = max(ybot, wrapped("F.s4_cap", x, y + 168, R["F.s4_cap"], F("reg", 38), scw, 50, GRAY, kind="strip caption"))
y = ybot + 44
d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 40

# --- legend
x = M
d.rounded_rectangle([x, y + 4, x + 70, y + 48], radius=8, fill=TINT, outline=HOUSE, width=4)
b = text("F.leg_gift", (x + 88, y), R["F.leg_gift"], F("semi", 40), kind="legend"); x = b[2] + 70
dashed_rect(x, y + 4, x + 70, y + 48, MUTE, width=3, dash=10, gap=7)
b = text("F.leg_none", (x + 88, y), R["F.leg_none"], F("semi", 40), kind="legend"); y += 64
text("F.leg_scale", (M, y), R["F.leg_scale"], F("reg", 36), GRAY, kind="legend"); y += 74

# --- the tiles
n = sum(1 for k in R if k.endswith(".seat") and k.startswith("M"))
SCALE = max(float(R[f"M{k:02d}.usd"]) for k in range(1, n + 1))   # the largest figure fills its tile's bar track
BARW = TW - 2 * PAD
renders.append(["scale", "scale", f"{SCALE:.2f}", BARW, 0, "bar track px for the largest figure"])
for side, lab in (("majority", "F.side_maj"), ("minority", "F.side_min")):
    text(lab, (M, y), R[lab], F("bold", 36), GRAY, kind="side label", rec=f"{lab};T.{lab[-3:]}_n;T.{lab[-3:]}_party"); y += 52
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 22
    ms = [k for k in range(1, n + 1) if R[f"M{k:02d}.side"] == side]
    for j, k in enumerate(ms):
        m = f"M{k:02d}"
        cx = M + (j % COLS) * (TW + GAP); cy = y + (j // COLS) * (TH + GAP)
        gift = R[f"{m}.gift"] == "yes"
        counted = R[f"{m}.in"] == "yes"
        assert counted, f"{m}: seats not in the count are drawn apart (none in this table)"
        if gift:
            d.rounded_rectangle([cx, cy, cx + TW, cy + TH], radius=14, fill=TINT, outline=HOUSE, width=4)
        else:
            d.rounded_rectangle([cx, cy, cx + TW, cy + TH], radius=14, fill="#FFFFFF")
            dashed_rect(cx, cy, cx + TW, cy + TH, MUTE)
        renders.append([f"{m}.tile", "tile", "filled" if gift else "dashed", cx, cy, f"w={TW};h={TH}"])
        el(f"{m}.tile", "tile fill", "filled" if gift else "dashed", f"{m}.gift")
        text(f"{m}.top", (cx + PAD, cy + 22), f"{R[m + '.seat']} · {R[m + '.ps']}", F("semi", 30), GRAY, kind="seat, party, state", rec=f"{m}.seat;{m}.ps")
        nm = R[f"{m}.name"]; fn = F("bold", 44)
        assert d.textlength(nm, font=fn) <= TW - 2 * PAD, nm
        text(f"{m}.name", (cx + PAD, cy + 62), nm, fn, INK, kind="name", rec=f"{m}.name")
        if f"{m}.title" in R:
            text(f"{m}.title", (cx + PAD, cy + 118), R[f"{m}.title"].upper(), F("bold", 30), DARK, kind="title", rec=f"{m}.title")
            el(f"{m}.title_src", "title as printed", R[f"{m}.title"], f"{m}.title")
        amt = R[f"{m}.label"]
        text(f"{m}.amount", (cx + PAD, cy + TH - 58), amt, F("serif", 62), INK if gift else MUTE, kind="amount", rec=f"{m}.label;{m}.usd", anchor="ls")
        bl = float(R[f"{m}.usd"]) / SCALE * BARW
        by = cy + TH - 40
        d.rounded_rectangle([cx + PAD, by, cx + PAD + BARW, by + 16], radius=4, fill=FAINT)
        if bl > 0:
            d.rounded_rectangle([cx + PAD, by, cx + PAD + max(bl, 8), by + 16], radius=4, fill=HOUSE)
        renders.append([f"{m}.bar", "bar", R[f"{m}.usd"], cx + PAD, by, f"len_px={bl:.2f}"])
        el(f"{m}.bar", "bar", R[f"{m}.usd"], f"{m}.usd")
    rows_ = (len(ms) + COLS - 1) // COLS
    y += rows_ * (TH + GAP) + 30

# --- foot
d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 36
y = wrapped("F.what", M, y, R["F.what"], F("reg", 36), W - 2 * M, 48, GRAY, kind="foot note", rec="F.what;T.late_pct") + 16
for k in ("FOOT.1", "FOOT.2", "FOOT.3"):
    y = wrapped(k, M, y, R[k], F("semi", 38), W - 2 * M, 50, INK, kind="foot (required)") + 6
y += 14
y = wrapped("F.source", M, y, R["F.source"], F("reg", 34), W - 2 * M, 46, GRAY, kind="source line")
H = y + 90
fig = img.crop((0, 0, W, H))

def save(im, path):
    with open(path, "xb") as fh:
        im.save(fh, "PNG")
save(fig, OUT / "figure.png")
for fn, hdr, data in (("elements.tsv", ["element_id", "kind", "text", "record_ids"], elements),
                      ("render_log.tsv", ["element_id", "kind", "text", "x", "y", "extra"], renders)):
    with open(OUT / fn, "x", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, delimiter="\t", lineterminator="\n"); wr.writerow(hdr); wr.writerows(data)
print(f"figure {W}x{H}; elements {len(elements)}; renders {len(renders)}; tile {TW}x{TH}")
