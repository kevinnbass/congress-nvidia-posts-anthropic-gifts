#!/usr/bin/env python3
"""Draws figure.png (3000 px wide) from record.tsv alone, with Pillow and the fonts in build/fonts/. Writes elements.tsv (every
text and number drawn, with its record ids) and render_log.tsv (what the draw calls put on the canvas: positions, and each bar's
length in pixels).

Usage: python3 -I -B build/build.py --record FILE --outdir DIR      (refuses existing output files)
Prints one line: the picture's size, the element and render counts, and the build day printed in the source line."""
import argparse, csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--record", required=True)
ap.add_argument("--outdir", required=True)
ARGS = ap.parse_args()
REC = Path(ARGS.record)
OUT = Path(ARGS.outdir)
OUT.mkdir(parents=True, exist_ok=True)
BUILT = "Built Dec. 8, 2026."  # the day the picture was built, printed in its source line; kept fixed so that the picture rebuilds

with open(REC, newline="", encoding="utf-8") as fh:
    R = {r["id"]: r["value"] for r in csv.DictReader(fh, delimiter="\t")}

FD = HERE / "fonts"
def F(name, size):
    p = {"reg": "Inter-Regular.otf", "semi": "Inter-SemiBold.otf", "bold": "Inter-Bold.otf", "serif": "NotoSerif-Bold.ttf"}[name]
    return ImageFont.truetype(str(FD / p), size)

PAPER = "#FAF8F5"; INK = "#1B1B1B"; GRAY = "#5A5A5A"; LIGHT = "#D9D4CE"; FAINT = "#ECE8E3"
OWN = "#3A6EA5"; ANT = "#C8643B"; KICK = "#A0482A"
W = 3000; M = 120
SCALE_MAX = 900000.0  # axis end; bars use one px-per-dollar for every member
X0 = 1340; X1 = 2600
PXD = (X1 - X0) / SCALE_MAX

elements = []   # id, kind, text, record ids
renders = []    # id, kind, text, x, y, extra


def el(eid, kind, text, recids):
    elements.append([eid, kind, text, recids])


def pos(v):
    """a position for the render log: at most four decimals"""
    return round(v, 4) if isinstance(v, float) else v


class Canvas:
    def __init__(self, h):
        self.img = Image.new("RGB", (W, h), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def text(self, eid, xy, s, font, fill=INK):
        self.d.text(xy, s, font=font, fill=fill)
        renders.append([eid, "text", s, pos(xy[0]), pos(xy[1]), ""])
        return self.d.textbbox(xy, s, font=font)


def wrap(d, s, font, width):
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


def draw_wrapped(cv, eid, x, y, s, font, width, lh, fill=INK):
    """Draws a wrapped string; logs it once, whole, so the render log holds the full text."""
    lines = wrap(cv.d, s, font, width)
    for i, ln in enumerate(lines):
        cv.d.text((x, y + i * lh), ln, font=font, fill=fill)
    renders.append([eid, "text", s, pos(x), pos(y), f"lines={len(lines)}"])
    return y + len(lines) * lh


def layout(cv):
    d = cv.d
    y = 100
    cv.text("F.kicker", (M, y), R["F.kicker"], F("semi", 42), KICK); el("F.kicker", "kicker", R["F.kicker"], "F.kicker")
    y += 80
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 50
    y = draw_wrapped(cv, "H.headline", M, y, R["H.headline"], F("serif", 108), W - 2 * M, 136); el("H.headline", "headline", R["H.headline"], "H.headline")
    y += 26
    y = draw_wrapped(cv, "F.subtitle", M, y, R["F.subtitle"], F("reg", 46), W - 2 * M, 62, GRAY); el("F.subtitle", "subtitle", R["F.subtitle"], "F.subtitle")
    y += 50
    # --- strip: three stats ---
    colw = (W - 2 * M - 2 * 80) // 3
    stats = [("T.owners_label", "F.stat_owners_cap", OWN), ("T.anthropic_label", "F.stat_anth_cap", ANT), ("F.times", "F.times_cap", INK)]
    ybot = y
    for i, (num, cap, col) in enumerate(stats):
        x = M + i * (colw + 80)
        d.rectangle([x, y, x + colw, y + 10], fill=col)
        cv.text(num, (x, y + 34), R[num], F("serif", 100)); el(num, "strip number", R[num], num)
        yy = draw_wrapped(cv, cap, x, y + 170, R[cap], F("reg", 40), colw, 52, GRAY); el(cap, "strip caption", R[cap], cap)
        ybot = max(ybot, yy)
    y = ybot + 40
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 36
    # zero and flip lines
    y = draw_wrapped(cv, "F.zero_line", M, y, R["F.zero_line"], F("semi", 44), W - 2 * M, 58); el("F.zero_line", "strip line", R["F.zero_line"], "F.zero_line;T.zero_names;T.members_with_no_anthropic_money")
    y += 14
    tri(d, M + 16, y + 30, 22)
    y = draw_wrapped(cv, "F.flip_line", M + 50, y, R["F.flip_line"], F("semi", 44), W - 2 * M - 50, 58); el("F.flip_line", "strip line", R["F.flip_line"], "F.flip_line;T.flip_names")
    y += 30
    # pairs
    cv.text("F.pairs_head", (M, y), R["F.pairs_head"], F("semi", 40), GRAY); el("F.pairs_head", "strip label", R["F.pairs_head"], "F.pairs_head")
    y += 64
    pw = (W - 2 * M - 60) // 2
    for n in range(1, 6):
        col = (n - 1) % 2; row = (n - 1) // 2
        x = M + col * (pw + 60); yy = y + row * 62
        b = cv.text(f"P{n}.text", (x, yy), R[f"P{n}.text"], F("reg", 42)); el(f"P{n}.text", "pair", R[f"P{n}.text"], f"P{n}.text;P{n}.organisation;P{n}.senator")
        cv.text(f"P{n}.usd_label", (b[2] + 22, yy), R[f"P{n}.usd_label"], F("bold", 42)); el(f"P{n}.usd_label", "pair amount", R[f"P{n}.usd_label"], f"P{n}.usd_label;P{n}.usd")
    y += 3 * 62 + 20
    y = draw_wrapped(cv, "NV.line1", M, y, R["NV.line1"], F("reg", 40), W - 2 * M, 54, GRAY); el("NV.line1", "nvidia line", R["NV.line1"], "NV.line1;NV.dates")
    y = draw_wrapped(cv, "NV.line2", M, y, R["NV.line2"], F("reg", 40), W - 2 * M, 54, GRAY); el("NV.line2", "nvidia line", R["NV.line2"], "NV.line2;NV.nvidia_employees_usd;NV.nvidia_pac_usd;NV.anthropic_employees_usd;NV.anthropic_employees_times_nvidia_employees")
    y += 40
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=3); y += 40
    # legend
    x = M
    d.rectangle([x, y + 10, x + 60, y + 42], fill=OWN); b = cv.text("F.leg_owners", (x + 76, y), R["F.leg_owners"], F("semi", 40)); el("F.leg_owners", "legend", R["F.leg_owners"], "F.leg_owners")
    x = b[2] + 70
    d.rectangle([x, y + 10, x + 60, y + 42], fill=ANT); b = cv.text("F.leg_anth", (x + 76, y), R["F.leg_anth"], F("semi", 40)); el("F.leg_anth", "legend", R["F.leg_anth"], "F.leg_anth")
    x = b[2] + 70
    tri(d, x + 18, y + 28, 22); b = cv.text("F.leg_flip", (x + 50, y), R["F.leg_flip"], F("semi", 40)); el("F.leg_flip", "legend", R["F.leg_flip"], "F.leg_flip")
    y += 62
    cv.text("F.leg_scale", (M, y), R["F.leg_scale"], F("reg", 36), GRAY); el("F.leg_scale", "legend", R["F.leg_scale"], "F.leg_scale")
    y += 70
    # axis ticks
    for v in range(0, 900001, 200000):
        xx = X0 + v * PXD
        s = f"${v:,}"
        tw = d.textlength(s, font=F("reg", 32))
        cv.text(f"AX.{v}", (xx - tw / 2, y), s, F("reg", 32), GRAY); el(f"AX.{v}", "axis tick", s, "scale")
    y += 52
    top = y
    RH = 96
    n = 0
    while f"S{n + 1:02d}.name" in R:
        n += 1
    for v in range(0, 900001, 200000):
        xx = X0 + v * PXD
        d.line([(xx, top), (xx, top + n * RH)], fill=FAINT if v else LIGHT, width=3 if v else 4)
    for i in range(1, n + 1):
        s = f"S{i:02d}"; ry = top + (i - 1) * RH
        if i > 1:
            d.line([(M, ry), (W - M, ry)], fill=FAINT, width=2)
        cv.text(f"{s}.name", (M, ry + 8), R[f"{s}.name"], F("bold", 48)); el(f"{s}.name", "senator name", R[f"{s}.name"], f"{s}.name")
        sub = R[f"{s}.party"] + ("  ·  " + R[f"{s}.role"] if R[f"{s}.role"] else "")
        if f"{s}.through_note" in R:
            sub += "  ·  " + R[f"{s}.through_note"]
        recs = f"{s}.party" + (f";{s}.role" if R[f"{s}.role"] else "") + (f";{s}.through_note" if f"{s}.through_note" in R else "")
        cv.text(f"{s}.sub", (M, ry + 60), sub, F("reg", 30), GRAY); el(f"{s}.sub", "party and role", sub, recs)
        for k, (key, col, by) in enumerate([("owners", OWN, ry + 14), ("anthropic", ANT, ry + 52)]):
            v = float(R[f"{s}.{key}_usd"]); L = v * PXD
            if v > 0:
                d.rounded_rectangle([X0, by, X0 + max(L, 6), by + 30], radius=4, fill=col)
            else:
                d.rectangle([X0, by - 2, X0 + 5, by + 32], fill=col)
            renders.append([f"{s}.{key}_bar", "bar", R[f"{s}.{key}_usd"], X0, by, f"px={L:.4f}"])
            lab = R[f"{s}.{key}_label"]
            lx = X0 + max(L, 6) + 16
            b = cv.text(f"{s}.{key}_label", (lx, by - 6), lab, F("semi", 34)); el(f"{s}.{key}_label", "bar label", lab, f"{s}.{key}_label;{s}.{key}_usd")
            if key == "anthropic" and R[f"{s}.anthropic_larger"] == "1":
                tri(d, b[2] + 30, by + 16, 20)
                renders.append([f"{s}.flip_mark", "mark", "triangle", pos(b[2] + 30), by, ""])
    y = top + n * RH + 30
    d.line([(M, y), (W - M, y)], fill=LIGHT, width=4); y += 40
    for rid in ("REQ.period", "REQ.owners", "REQ.employees", "REQ.why", "REQ.roster"):
        y = draw_wrapped(cv, rid, M, y, R[rid], F("semi" if rid == "REQ.why" else "reg", 38), W - 2 * M, 52, INK); el(rid, "foot", R[rid], rid)
        y += 10
    y += 14
    built = R.get("F.built", "")
    src = R["F.source_head"] + R["REQ.sources"] + ". " + R["F.source_tail"] + " " + built
    y = draw_wrapped(cv, "F.source", M, y, src, F("reg", 34), W - 2 * M, 46, GRAY); el("F.source", "source line", src, "F.source_head;REQ.sources;F.source_tail;F.built")
    return y + 90


def tri(d, cx, cy, r):
    d.polygon([(cx, cy - r), (cx - r, cy + r * 0.8), (cx + r, cy + r * 0.8)], fill=INK)


def main():
    R.setdefault("F.built", BUILT)
    probe = Canvas(10)
    h = layout(probe)
    elements.clear(); renders.clear()
    cv = Canvas(int(h))
    layout(cv)
    with open(OUT / "figure.png", "xb") as fh:
        cv.img.save(fh, format="PNG")
    for name, hdr, rows in (("elements.tsv", ["element_id", "kind", "text", "record_ids"], elements),
                            ("render_log.tsv", ["element_id", "kind", "text", "x", "y", "extra"], renders)):
        with open(OUT / name, "x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(hdr); w.writerows(rows)
    print(f"figure.png {W}x{cv.img.height}; elements {len(elements)}; renders {len(renders)}; built '{R['F.built']}'")


if __name__ == "__main__":
    main()
