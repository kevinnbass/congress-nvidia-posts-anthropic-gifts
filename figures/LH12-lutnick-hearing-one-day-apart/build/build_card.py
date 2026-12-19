#!/usr/bin/env python3
"""Draw the card from build/spec.json: paper, ink and one accent colour, Newsreader for the headline and the number, Inter
for the rest; squarish (at most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two font files
in build/fonts/ and the crop picture beside it) and <out>.png at 3000 px wide, rendered by headless Google
Chrome, then reports the size, the ratio and whether any text overflowed its box.

    python3 -I -B build/build_card.py build/spec.json figure

The spec: kicker, headline (list of [text, "ink"|"accent"] runs, each run after the first beginning a line of its own), rows (list of {who, when (optional), text, crop (optional:
{image, caption}, set beside the row's text, its caption under the text)}; [[...]] in a text marks highlighted words), strip (list of {date, event, key}:
points evenly spaced on one line, left to right, the date above in the accent colour, the event below; a point whose date
may carry "hollow": true and is then drawn hollow; this card draws both alike; the points share the width evenly), number (in the accent colour, with the accent rule beside it),
number_label, foot_small, order (the blocks between the headline and the foot, in drawing order). Every speaker's name
is grey. All rows are drawn alike: one class, one size, one weight; a row may carry "weight" only to show a planted fault. Every colour is in the one table below. The
browser's scratch profile goes to the system's temporary folder, or to the folder named in the environment variable
CARD_SCRATCH.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0", "panel": "#eeebe2",
        "accent": "#c96442", "accent_text": "#9a3e20", "bar_before": "#b9b3a6", "highlight": "#f3d9cf"}
W = 1200            # CSS pixels; rendered at 2.5 times: 3000 px
SCALE = 2.5
MAX_RATIO = 1.25

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:40px 54px 34px 54px}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:1px;color:MUTED;text-transform:uppercase;padding-bottom:12px;border-bottom:2px solid HAIR}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.04;letter-spacing:-0.8px;margin:20px 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.numrow{display:flex;align-items:stretch;gap:26px;margin:16px 0 4px 0}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPX;line-height:0.95;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT}
.numlabel{font-size:LABELPX;line-height:1.22;color:INK;align-self:center;font-weight:500}
.rows{margin-top:16px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0 ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:WHOPX;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
.when .nw{white-space:nowrap}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:MUTED;margin-left:14px}
.said{font-size:ROWPX;line-height:1.24;font-weight:400;margin-top:6px}
.said .hl{background:linear-gradient(transparent 62%, HIGHLIGHT 62%)}
.bars{margin-top:20px;border-top:2px solid HAIR;padding-top:6px}
.brow{display:grid;grid-template-columns:250px 1fr;align-items:center;padding:8px 0;border-bottom:2px solid HAIR}
.blabel{font-weight:700;font-size:30px;line-height:1.2}
.bline{display:grid;grid-template-columns:160px 1fr 230px;align-items:center;height:38px}
.bwhen{font-size:28px;color:MUTED}
.btrack{display:block;height:24px;position:relative}
.bar{display:block;height:24px;min-width:3px}
.bar.a{background:BAR_BEFORE}
.bar.b{background:ACCENT}
.bval{font-size:29px;font-weight:600;padding-left:16px;font-variant-numeric:tabular-nums;white-space:nowrap}
.bnote{font-size:28px;line-height:1.3;color:INK2;margin:10px 0 0 0}
.rowgrid{display:grid;grid-template-columns:1fr 520px;gap:26px;align-items:start;margin-top:6px}
.rowgrid .said{margin-top:0}
.rowgrid .left{display:flex;flex-direction:column;justify-content:space-between;align-self:stretch}
.crop img{display:block;width:100%;border:2px solid HAIR}
.strip{margin-top:14px;padding:0 0 8px 0;border-bottom:2px solid HAIR}
.sline{position:relative;display:grid;grid-template-columns:repeat(NPTS,1fr);column-gap:18px}
.sline:before{content:"";position:absolute;left:LINEL%;right:LINEL%;top:CENTERpx;border-top:4px solid HAIR}
.spt{position:relative;text-align:center}
.sdate{font-weight:700;font-size:SDATEPX;line-height:1.2;color:ACCENT_TEXT;height:SDATEHpx;white-space:nowrap}
.sdot{display:block;width:28px;height:28px;border-radius:50%;margin:4px auto 6px auto;background:ACCENT;border:5px solid ACCENT;position:relative}
.sdot.hollow{background:PAPER}
.sevent{font-size:SEVENTPX;line-height:1.18;text-wrap:pretty;color:INK2}
.cropcap{font-size:28px;line-height:1.25;color:MUTED;margin:6px 0 0 0}
.footb{font-size:30px;line-height:1.3;font-weight:700;margin:20px 0 0 0}
.foots{font-size:FOOTPX;line-height:1.25;color:MUTED;margin:10px 0 0 0}
"""


def esc(t):
    return html.escape(t, quote=False)


def nowrap_dates(t):
    """A date in a speaker's note kept whole on one line (so a year never stands alone on the next)."""
    return re.sub(r"([A-Z][a-z]{2,8}\.? \d{1,2}, \d{4})", r'<span class="nw">\1</span>', t)


def marked(t):
    """Text with [[...]] marking the key words: escaped, the marked part wrapped in a highlight span."""
    out = []
    for i, part in enumerate(re.split(r"\[\[(.*?)\]\]", t)):
        out.append(f'<span class="hl">{esc(part)}</span>' if i % 2 else esc(part))
    return "".join(out)


def bar_widths(row):
    top = max(row["a_value"], row["b_value"])
    return round(100 * row["a_value"] / top, 2), round(100 * row["b_value"] / top, 2)


def page(spec, fontdir):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]),
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_BEFORE", LOOK["bar_before"]), ("HIGHLIGHT", LOOK["highlight"]), ("CENTER", str(spec.get("strip_center", 54)))):
        css = css.replace(k, v)
    css = css.replace("HEADPX", f"{spec.get('head_px', 62)}px").replace("NUMPX", f"{spec.get('num_px', 150)}px").replace("ROWPX", f"{spec.get('row_px', 37)}px").replace("ROWPAD", str(spec.get("row_pad", 16))).replace("LABELPX", f"{spec.get('label_px', 33)}px")
    n = max(1, len(spec.get("strip", [])))
    css = (css.replace("WHOPX", f"{spec.get('who_px', 28)}px").replace("NPTS", str(n)).replace("LINEL", str(round(50 / n, 2)))
           .replace("SDATEPX", f"{spec.get('sdate_px', 28)}px").replace("SDATEH", str(round(spec.get('sdate_px', 28) * 1.3)))
           .replace("SEVENTPX", f"{spec.get('sevent_px', 28)}px").replace("FOOTPX", f"{spec.get('foot_px', 28)}px"))
    # each run of the title after the first begins a line of its own (a line break before it)
    h = "<br>".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    blocks = {}
    blocks["rows"] = '<div class="rows">' + "".join(
        f'<div class="row"><div class="who">{esc(r["who"])}{("<span class=when>" + nowrap_dates(esc(r["when"])) + "</span>") if r.get("when") else ""}</div>'
        + (f'<div class="rowgrid"><div class="left"><div class="said">{marked(r["text"])}</div><p class="cropcap">{esc(r["crop"]["caption"])}</p></div><div class="crop"><img src="{esc(r["crop"]["image"])}" alt=""></div></div>'
           if r.get("crop") else f'<div class="said"{(' style="font-weight:' + str(r["weight"]) + '"') if r.get("weight") else ""}>{marked(r["text"])}</div>') + '</div>' for r in spec.get("rows", [])) + "</div>"
    blocks["num"] = (f'<div class="numrow"><div class="bar0"></div><div class="num">{esc(spec["number"])}</div>'
                     f'<div class="numlabel">{esc(spec["number_label"])}</div></div>') if spec.get("number") else ""
    bars = ""
    for r in spec.get("bars", []):
        wa, wb = bar_widths(r)
        bars += (f'<div class="brow"><div class="blabel">{esc(r["label"])}</div><div class="bpair">'
                 f'<div class="bline"><span class="bwhen">{esc(r["a_when"])}</span><span class="btrack"><span class="bar a" data-value="{r["a_value"]}" style="width:{wa}%"></span></span><span class="bval">{esc(r["a_text"])}</span></div>'
                 f'<div class="bline"><span class="bwhen">{esc(r["b_when"])}</span><span class="btrack"><span class="bar b" data-value="{r["b_value"]}" style="width:{wb}%"></span></span><span class="bval">{esc(r["b_text"])}</span></div>'
                 f'</div></div>')
    blocks["bars"] = (f'<div class="bars">{bars}</div>' + (f'<p class="bnote">{esc(spec["bars_note"])}</p>' if spec.get("bars_note") else "")) if bars else ""
    pts = spec.get("strip", [])
    blocks["strip"] = ('<div class="strip"><div class="sline">' + "".join(
        f'<div class="spt"><div class="sdate">{esc(p["date"])}</div><span class="sdot{" hollow" if p.get("hollow") else ""}"></span><div class="sevent">{esc(p["event"])}</div></div>'
        for i, p in enumerate(pts)) + '</div></div>') if pts else ""
    body = "".join(blocks[k] for k in spec.get("order", ["rows", "strip", "num"]))
    footb = f'<p class="footb">{esc(spec["foot_bold"])}</p>' if spec.get("foot_bold") else ""
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec.get("foot_small", []))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker"><span>{esc(spec["kicker"])}</span></div><h1>{h}</h1>{body}{footb}{foots}</div>'
            '<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{const c=document.getElementById("card");'
            'const bad=[...document.querySelectorAll(".num,.kicker span,.bval,.bwhen,.sdate")].filter(e=>e.scrollWidth>e.clientWidth+1).length'
            '+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length;'
            'const lines=e=>{if(!e)return 0;const r=document.createRange();r.selectNodeContents(e);return new Set([...r.getClientRects()].filter(x=>x.width>0).map(x=>Math.round(x.top))).size;};'
            'const rects=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width>0);};'
            'const kl=lines(document.querySelector(".kicker span"));'
            'const h1=document.querySelector("h1"),ac=document.querySelector("h1 .accent"),ink=document.querySelector("h1 .ink");'
            'let ah=0;if(h1&&ac&&ink){const a=rects(ac)[0],i=rects(ink),l=h1.getBoundingClientRect();ah=(a&&i.length&&Math.abs(a.left-l.left)<=1&&a.top>i[i.length-1].top+1)?1:0;}'
            'const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");'
            'document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";KL="+kl+";AH="+ah+";FONTS="+f;}));</script></body></html>')


def chrome(args, profile):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    spec = json.loads(Path(argv[0]).read_text())
    out = Path(argv[1]).resolve()
    fontdir = spec.get("fonts_dir", "build/fonts")
    htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, fontdir))
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)   # the browser's scratch profile
    try:
        r = chrome(["--dump-dom", f"--window-size={W},1600", htmlp.as_uri()], profile)
        m = re.search(r"<title>H=(\d+);BAD=(\d+);KL=(\d+);AH=(\d+);FONTS=([^<]*)</title>", r.stdout)
        if not m:
            print("could not measure the card:", r.stderr[-400:], file=sys.stderr); return 1
        hgt, bad, kl, ah, fonts = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
        r2 = chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{hgt}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
        if not out.with_suffix(".png").exists():
            print("no picture written:", r2.stderr[-400:], file=sys.stderr); return 1
    finally:
        shutil.move(profile, profile + ".done")   # the scratch profile is left in the temporary folder
    ratio = hgt / W
    ok_fonts = "newsreader" in fonts and "inter" in fonts
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(hgt * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); "
          f"boxes overflowing or pictures missing {bad}; kicker lines {kl}; title's accent at a line's head {'yes' if ah else 'no'}; fonts loaded: {fonts or 'NONE'}")
    return 0 if ratio <= MAX_RATIO and bad == 0 and kl == 1 and ah == 1 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
