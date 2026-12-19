#!/usr/bin/env python3
"""Draw the card from build/spec.json: paper, ink and one accent colour, Newsreader for the headline and the number, Inter
for the rest; squarish (at most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two font files
in build/fonts/ and the crop pictures beside it) and <out>.png at 3000 px wide, rendered by headless Google
Chrome, then reports the size, the ratio and whether any text overflowed its box.

    python3 -I -B build/build_card.py build/spec.json figure

The spec: kicker, headline (list of [text, "ink"|"accent"] runs; "{L1.title}" is filled from build/quotes_spec.tsv), rows
(list of {who, when, quote_id, heavy (optional: the witness's words, set heavier), text}; a row whose quote_id is in
build/quotes_spec.tsv takes its text from there, the one file that holds the hearing's words; [[...]] marks highlighted
words), bars ({head, items: [{when, who, doc, value, text, accent}]}: one bar a line, all on one scale, the longest value
the full track; the accent bar in the accent colour, the others one grey), number, number_label, crops (list of {images,
gap, caption}: the pictures of one group stacked, with a thin rule and a "..." line between them when gap is set),
foot_small, order (the blocks between the headline and the foot: row1, row2, bars, num, crops). Every speaker's or
document's name is grey; the accent colour marks the second run of the headline, the accent bar and the rule beside the
number. (Here the headline is all ink and the big number is in the accent colour.) The drawn bars are measured in the page and written to record/bars_drawn.tsv (in pixels of the picture). Every colour is in the one table below. The
browser's scratch profile goes to the system's temporary folder, or to the folder named in the environment variable
CARD_SCRATCH.
"""
import csv, html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0", "panel": "#eeebe2",
        "accent": "#c96442", "accent_text": "#9a3e20", "bar_before": "#b9b3a6", "bar_before": "#b9b3a6", "highlight": "#f3d9cf"}
W = 1200            # CSS pixels; rendered at 2.5 times: 3000 px
SCALE = 2.5
MAX_RATIO = 1.25

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:36px 54px 30px 54px}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:2.4px;color:MUTED;text-transform:uppercase;padding-bottom:12px;border-bottom:2px solid HAIR}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.04;letter-spacing:-0.8px;margin:18px 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.numrow{display:flex;align-items:stretch;gap:26px;margin:14px 0 0 0;padding-top:14px}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPX;line-height:0.95;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT}
.numlabel{font-size:LABELPX;line-height:1.2;color:INK;align-self:center;font-weight:500}
.rows{margin-top:14px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0 ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.25;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:MUTED;margin-left:14px}
.said{font-size:ROWPX;line-height:1.22;font-weight:400;margin-top:6px}
.row.heavy .said{font-weight:600}
.said .hl{background:linear-gradient(transparent 62%, HIGHLIGHT 62%)}
.bars{margin-top:14px;border-top:2px solid HAIR;padding-top:8px}
.bhead{font-weight:700;font-size:28px;line-height:1.25;color:INK2;margin:0 0 6px 0}
.brow{display:grid;grid-template-columns:1fr 600px;align-items:center;column-gap:18px;padding:6px 0;border-bottom:2px solid HAIR}
.blab{grid-column:1 / 3;font-size:28px;line-height:1.2}
.bwhen{font-size:28px;line-height:1.2;font-weight:600;color:INK}
.bwho{font-weight:400;color:INK2}
.btrack{display:block;height:30px;position:relative}
.bar{display:block;height:30px}
.bar.grey{background:BAR_BEFORE}
.bar.acc{background:ACCENT}
.bval{font-size:30px;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.1}
.bdoc{font-size:28px;font-weight:400;color:MUTED;white-space:nowrap;margin-left:12px;font-variant-numeric:normal}
.gap{display:flex;align-items:center;gap:14px;margin:2px 0;color:MUTED;font-size:28px;line-height:1}
.gap::before,.gap::after{content:"";flex:1;border-top:2px solid HAIR}
.crop{margin-top:16px}
.crop img{display:block;width:100%;border:2px solid HAIR}
.cropcap{font-size:28px;line-height:1.22;color:MUTED;margin:6px 0 0 0}
.footb{font-size:30px;line-height:1.3;font-weight:700;margin:20px 0 0 0}
.foots{font-size:28px;line-height:1.22;color:MUTED;margin:10px 0 0 0}
"""


def esc(t):
    return html.escape(t, quote=False)


def marked(t):
    """Text with [[...]] marking the key words: escaped, the marked part wrapped in a highlight span."""
    out = []
    for i, part in enumerate(re.split(r"\[\[(.*?)\]\]", t)):
        out.append(f'<span class="hl">{esc(part)}</span>' if i % 2 else esc(part))
    return "".join(out)


def page(spec, fontdir):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]),
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_BEFORE", LOOK["bar_before"]), ("HIGHLIGHT", LOOK["highlight"])):
        css = css.replace(k, v)
    css = css.replace("HEADPX", f"{spec.get('head_px', 62)}px").replace("NUMPX", f"{spec.get('num_px', 150)}px").replace("ROWPX", f"{spec.get('row_px', 37)}px").replace("ROWPAD", str(spec.get("row_pad", 16))).replace("LABELPX", f"{spec.get('label_px', 33)}px")
    h = "".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    blocks = {}
    for i, r in enumerate(spec.get("rows", []), 1):
        blocks[f"row{i}"] = ('<div class="rows">' f'<div class="row{" heavy" if r.get("heavy") else ""}"><div class="who">{esc(r["who"])}{("<span class=when>" + esc(r["when"]) + "</span>") if r.get("when") else ""}</div>'
                             f'<div class="said">{marked(r["text"])}</div></div></div>')
    blocks["num"] = (f'<div class="numrow"><div class="bar0"></div><div class="num">{esc(spec["number"])}</div>'
                     f'<div class="numlabel">{esc(spec["number_label"])}</div></div>') if spec.get("number") else ""
    b = spec.get("bars")
    if b:
        top = max(x["value"] for x in b["items"])
        rows = "".join(f'<div class="brow"><div class="blab"><span class="bwhen">{esc(x["when"])}</span> <span class="bwho">· {esc(x["who"])}</span></div>'
                       f'<span class="btrack"><span class="bar {"acc" if x.get("accent") else "grey"}" data-value="{x["value"]}" style="width:{100 * x["value"] / top:.4f}%"></span></span>'
                       f'<div class="bval">{esc(x["text"])}<span class="bdoc">{esc(x["doc"])}</span></div></div>' for x in b["items"])
        blocks["bars"] = f'<div class="bars"><p class="bhead">{esc(b["head"])}</p>{rows}</div>'
    crops = ""
    for c in spec.get("crops", []):
        imgs = ('<p class="gap">...</p>' if c.get("gap") else "").join(f'<img src="{esc(i)}" alt="">' for i in c["images"])
        crops += f'<div class="crop">{imgs}<p class="cropcap">{esc(c["caption"])}</p></div>'
    blocks["crops"] = crops
    body = "".join(blocks[k] for k in spec["order"])
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec.get("foot_small", []))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker"><span>{esc(spec["kicker"])}</span></div><h1>{h}</h1>{body}{foots}</div>'
            '<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{const c=document.getElementById("card");'
            'const bad=[...document.querySelectorAll(".num,.kicker span,.bval,.bdoc,.bwhen")].filter(e=>e.scrollWidth>e.clientWidth+1).length'
            '+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length;'
            'const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");'
            'const bars=[...document.querySelectorAll(".bar")].map(e=>{const r=e.getBoundingClientRect(),t=e.parentElement.getBoundingClientRect();return [e.dataset.value,t.left,r.top+r.height/2,t.width,r.width].join(",")}).join("|");'
            'document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";FONTS="+f+";BARS="+bars;}));</script></body></html>')


def chrome(args, profile):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    sp = importlib.util.spec_from_file_location("make_record", Path(__file__).resolve().parent / "make_record.py")
    mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    spec = mk.resolved_spec() if Path(argv[0]).resolve() == (mk.HERE / "build" / "spec.json").resolve() else json.loads(Path(argv[0]).read_text())
    out = Path(argv[1]).resolve()
    fontdir = spec.get("fonts_dir", "build/fonts")
    htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, fontdir))
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)   # the browser's scratch profile
    try:
        r = chrome(["--dump-dom", f"--window-size={W},1600", htmlp.as_uri()], profile)
        m = re.search(r"<title>H=(\d+);BAD=(\d+);FONTS=([^;<]*);BARS=([^<]*)</title>", r.stdout)
        if not m:
            print("could not measure the card:", r.stderr[-400:], file=sys.stderr); return 1
        hgt, bad, fonts = int(m.group(1)), int(m.group(2)), m.group(3)
        bars = [x.split(",") for x in m.group(4).split("|") if x]
        with open(out.parent / "record" / "bars_drawn.tsv", "w", encoding="utf-8") as fh:
            fh.write("value\ttrack_left_px\tbar_middle_y_px\ttrack_width_px\tbar_width_px\n")
            for v, l, y, tw, bw in bars:
                fh.write(f"{v}\t{float(l) * SCALE:.2f}\t{float(y) * SCALE:.2f}\t{float(tw) * SCALE:.2f}\t{float(bw) * SCALE:.2f}\n")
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
