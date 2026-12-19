#!/usr/bin/env python3
"""Draw the card from build/spec.json: paper, ink and one accent colour, Newsreader for the headline and the number, Inter
for the rest; squarish (at most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two font files
in build/fonts/ and the crop picture beside it) and <out>.png at 3000 px wide, rendered by headless Google
Chrome, then reports the size, the ratio and whether any text overflowed its box.

    python3 -I -B build/build_card.py build/spec.json figure

The spec: kicker, headline (list of [text, "ink"|"accent"] runs), rows (list of {who, when (optional), text} or of
{lines: [{who, text}, ...]}, two short lines each with its speaker; [[...]] in a text marks highlighted words; every row's
words are drawn in the same regular weight), flow (the review panel: head, from, from_sub, words over the arrow, boxes [{box,
mark: approved|disagreed}], marks_head (a small grey head set directly over the column of the marks, read before any of
them), under, note), number (in the accent colour, with the accent rule beside it), number_label, crop
({image, caption}: the page's lines, centred in the text column, the caption under them), foot_small, order (the blocks between
the headline and the foot, in drawing order). Every speaker's or document's name is grey. A tick in the accent colour marks
"approved"; a grey cross marks "disagreed". Every colour is in the one table below. The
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
.card{width:1200px;padding:28px SIDEPADpx 22px SIDEPADpx}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:2.4px;color:MUTED;text-transform:uppercase;padding-bottom:12px;border-bottom:2px solid HAIR}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.04;letter-spacing:-0.8px;margin:GAPpx 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.numrow{display:flex;align-items:stretch;gap:26px;margin:12px 0 4px 0}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPX;line-height:0.95;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT}
.numlabel{font-size:LABELPX;line-height:1.22;color:INK;align-self:center;font-weight:500}
.rows{margin-top:12px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0 ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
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
.sline{position:relative;display:grid;grid-template-columns:0.8fr 1fr 0.9fr 1.7fr;column-gap:18px}
.sline:before{content:"";position:absolute;left:8%;right:19%;top:CENTERpx;border-top:4px solid HAIR}
.spt{position:relative;text-align:center}
.sdate{font-weight:700;font-size:28px;line-height:1.2;color:ACCENT_TEXT;height:36px;white-space:nowrap}
.sdot{display:block;width:28px;height:28px;border-radius:50%;margin:4px auto 6px auto;background:ACCENT;border:5px solid ACCENT;position:relative}
.sdot.hollow{background:PAPER}
.sevent{font-size:28px;line-height:1.18;color:INK2}
.sub{padding:4px 0}
.sub + .sub{margin-top:6px}
.flow{margin-top:8px;padding:6px 0 8px 0;border-bottom:2px solid HAIR}
.fhead{font-weight:700;font-size:28px;line-height:1.2;letter-spacing:0.6px;text-transform:uppercase;color:INK2;margin-bottom:2px}
.fgrid{display:grid;grid-template-columns:250px 1fr 300px 230px;align-items:center;column-gap:0}
.fbox{border:3px solid INK2;padding:8px 14px;font-weight:700;font-size:28px;line-height:1.15;text-transform:uppercase;letter-spacing:0.6px;color:INK;background:PANEL}
.fbox small{display:block;font-size:28px;font-weight:500;text-transform:none;letter-spacing:0;color:INK2;margin-top:4px}
.fmid{padding:0 18px 0 18px}
.fwords{font-size:28px;line-height:1.2;color:INK2;text-align:center;margin-bottom:8px}
.farrow{position:relative;height:4px;background:INK2;margin-right:12px}
.farrow:after{content:"";position:absolute;right:-14px;top:-10px;border-left:16px solid INK2;border-top:12px solid transparent;border-bottom:12px solid transparent}
.fcol{border-left:4px solid INK2;padding-left:16px;display:flex;flex-direction:column;gap:8px}
.fcol .fbox{padding:4px 14px}
.fmhead{font-size:28px;line-height:1.2;color:MUTED;padding:0 0 4px 18px;align-self:end}
.fmarks{display:flex;flex-direction:column;gap:8px;padding-left:18px}
.fmark{display:flex;align-items:center;gap:12px;height:47px;font-size:28px;font-weight:700}
.fmark svg{flex:none}
.fmark.approved{color:ACCENT_TEXT}
.fmark.disagreed{color:MUTED}
.funder{display:grid;grid-template-columns:250px 1fr 300px 230px;font-size:28px;color:MUTED;margin-top:8px}
.funder span{grid-column:3 / 5;padding-left:20px}
.fnote{font-size:28px;line-height:1.25;color:INK2;margin:6px 0 0 0}
.numrow{display:flex;align-items:stretch;gap:26px;margin:8px 0 4px 0}
.cropblock{margin-top:10px}
.cropblock img{display:block;width:CROPPCT%;margin:0 auto;border:2px solid HAIR}
.cropcap{font-size:28px;line-height:1.25;color:MUTED;margin:6px 0 0 0}
.footb{font-size:30px;line-height:1.3;font-weight:700;margin:20px 0 0 0}
.foots{font-size:28px;line-height:1.25;color:MUTED;margin:10px 0 0 0}
"""


def esc(t):
    return html.escape(t, quote=False)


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
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_BEFORE", LOOK["bar_before"]), ("HIGHLIGHT", LOOK["highlight"]), ("CENTER", "54"), ("PANEL", LOOK["panel"])):
        css = css.replace(k, v)
    css = css.replace("HEADPX", f"{spec.get('head_px', 62)}px").replace("NUMPX", f"{spec.get('num_px', 150)}px").replace("ROWPX", f"{spec.get('row_px', 37)}px").replace("ROWPAD", str(spec.get("row_pad", 16))).replace("LABELPX", f"{spec.get('label_px', 33)}px").replace("SIDEPAD", str(spec.get("side_pad", 54))).replace("CROPPCT", str(spec.get("crop_pct", 100))).replace("GAPpx", f"{spec.get('head_gap', 20)}px")
    h = "".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    blocks = {}
    def said(x):
        return f'<div class="said">{marked(x["text"])}</div>'
    def row(r):
        if r.get("lines"):
            return '<div class="row">' + "".join(f'<div class="sub"><div class="who">{esc(x["who"])}{("<span class=when>" + esc(x["when"]) + "</span>") if x.get("when") else ""}</div>{said(x)}</div>' for x in r["lines"]) + '</div>'
        return (f'<div class="row"><div class="who">{esc(r["who"])}{("<span class=when>" + esc(r["when"]) + "</span>") if r.get("when") else ""}</div>'
                + said(r) + '</div>')
    blocks["rows"] = '<div class="rows">' + "".join(row(r) for r in spec.get("rows", [])) + "</div>"
    f = spec.get("flow")
    if f:
        tick = '<svg width="44" height="44" viewBox="0 0 44 44"><path d="M6 23 L17 34 L38 9" fill="none" stroke="ACC" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'.replace("ACC", LOOK["accent"])
        cross = '<svg width="44" height="44" viewBox="0 0 44 44"><path d="M9 9 L35 35 M35 9 L9 35" fill="none" stroke="GREY" stroke-width="7" stroke-linecap="round"/></svg>'.replace("GREY", LOOK["muted"])
        marks = "".join(f'<div class="fmark {b["mark"]}">{tick if b["mark"] == "approved" else cross if b["mark"] == "disagreed" else ""}<span>{esc(b["mark"]) if b["mark"] != "none" else ""}</span></div>' for b in f["boxes"])
        blocks["flow"] = (f'<div class="flow"><div class="fhead">{esc(f["head"])}</div><div class="fgrid">'
                          + (f'<div></div><div></div><div></div><div class="fmhead">{esc(f["marks_head"])}</div>' if f.get("marks_head") else "") +
                          f'<div class="fbox">{esc(f["from"])}<small>{esc(f["from_sub"])}</small></div>'
                          f'<div class="fmid"><div class="fwords">{esc(f["words"])}</div><div class="farrow"></div></div>'
                          f'<div class="fcol">' + "".join(f'<div class="fbox">{esc(b["box"])}</div>' for b in f["boxes"]) + '</div>'
                          f'<div class="fmarks">{marks}</div></div>'
                          f'<div class="funder"><span>{esc(f["under"])}</span></div><p class="fnote">{esc(f["note"])}</p></div>')
    else:
        blocks["flow"] = ""
    c = spec.get("crop")
    blocks["crop"] = (f'<div class="cropblock"><img src="{esc(c["image"])}" alt=""><p class="cropcap">{esc(c["caption"])}</p></div>') if c else ""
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
            'const bad=[...document.querySelectorAll(".num,.kicker span,.bval,.bwhen,.sdate,.fbox,.fmark,.fwords")].filter(e=>e.scrollWidth>e.clientWidth+1).length'
            '+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length;'
            'const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");'
            'document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";FONTS="+f;}));</script></body></html>')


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
        m = re.search(r"<title>H=(\d+);BAD=(\d+);FONTS=([^<]*)</title>", r.stdout)
        if not m:
            print("could not measure the card:", r.stderr[-400:], file=sys.stderr); return 1
        hgt, bad, fonts = int(m.group(1)), int(m.group(2)), m.group(3)
        r2 = chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{hgt}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
        if not out.with_suffix(".png").exists():
            print("no picture written:", r2.stderr[-400:], file=sys.stderr); return 1
    finally:
        shutil.move(profile, profile + ".done")   # the scratch profile is left in the temporary folder
    ratio = hgt / W
    ok_fonts = "newsreader" in fonts and "inter" in fonts
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(hgt * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); "
          f"boxes overflowing or pictures missing {bad}; fonts loaded: {fonts or 'NONE'}")
    return 0 if ratio <= MAX_RATIO and bad == 0 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
