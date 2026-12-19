#!/usr/bin/env python3
"""Draw the card from build/spec.json (filled by build/make_record.py from the held rows): paper, ink and one accent colour,
Newsreader for the headline and the number, Inter for the rest; squarish (at most 1.25 times as tall as wide). Writes
<out>.html (self-contained but for the two font files in build/fonts/) and <out>.png at 3000 px wide, rendered by headless
Google Chrome, then reports the size, the ratio and whether any text overflowed its box.

    python3 -I -B build/build_card.py build/spec.json figure

The panel ("pairs"): one block a line, each line a pair of bars, Anthropic's then Nvidia's, all six on one scale (the largest
value is the full track). Anthropic's bars are in the accent colour, Nvidia's in grey; a value of 0 is printed "$0" and
drawn with no bar. The drawn tracks and bars are measured in the page and written to record/bars_drawn.tsv (in pixels of the
picture). Every colour is in the one table below. The browser's scratch profile goes to the system's temporary folder, or
to the folder named in the environment variable CARD_SCRATCH.
"""
import html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0",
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
.card{width:1200px;padding:32px 54px 26px 54px}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:2.4px;color:MUTED;text-transform:uppercase;padding-bottom:12px;border-bottom:2px solid HAIR}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.06;letter-spacing:-0.8px;margin:18px 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.numrow{display:flex;align-items:stretch;gap:26px;margin:16px 0 0 0;padding-top:4px}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPX;line-height:0.95;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT}
.numcol{display:flex;flex-direction:column;gap:8px}
.numlabel{font-size:LABELPX;line-height:1.22;color:INK;font-weight:500}
.rows{margin-top:16px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0 ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.25;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:MUTED;margin-left:14px}
.said{font-size:ROWPX;line-height:1.22;font-weight:400;margin-top:6px}
.said .hl{background:linear-gradient(transparent 60%, HIGHLIGHT 60%)}
.pairs{margin-top:16px}
.bhead{font-weight:700;font-size:28px;line-height:1.25;color:INK2;margin:0 0 4px 0}
.pline{padding:8px 0 8px 0;border-bottom:2px solid HAIR}
.plab{font-size:30px;line-height:1.2;font-weight:600;color:INK}
.pnote{font-size:28px;line-height:1.2;color:MUTED;margin:2px 0 6px 0}
.prow{display:grid;grid-template-columns:170px 1fr 160px;align-items:center;column-gap:16px;padding:1px 0}
.pname{font-size:28px;line-height:1.2;font-weight:500;color:INK2}
.ptrack{display:block;height:34px;position:relative}
.bar{display:block;height:34px}
.bar.grey{background:BAR_BEFORE}
.bar.acc{background:ACCENT}
.pval{font-size:32px;font-weight:650;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.1;text-align:right}
.note{font-size:28px;line-height:1.25;color:MUTED;margin:14px 0 0 0}
.foots{font-size:28px;line-height:1.22;color:MUTED;margin:12px 0 0 0;padding-top:12px;border-top:2px solid HAIR}
"""


def esc(t):
    return html.escape(t, quote=False)


def marked(t):
    out = []
    for i, part in enumerate(re.split(r"\[\[(.*?)\]\]", t)):
        out.append(f'<span class="hl">{esc(part)}</span>' if i % 2 else esc(part))
    return "".join(out)


def page(spec, fontdir):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]),
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_BEFORE", LOOK["bar_before"]), ("HIGHLIGHT", LOOK["highlight"])):
        css = css.replace(k, v)
    css = (css.replace("HEADPX", f"{spec.get('head_px', 62)}px").replace("NUMPX", f"{spec.get('num_px', 150)}px").replace("ROWPX", f"{spec.get('row_px', 37)}px")
           .replace("ROWPAD", str(spec.get("row_pad", 16))).replace("LABELPX", f"{spec.get('label_px', 33)}px"))
    h = "".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    blocks = {}
    for i, r in enumerate(spec.get("rows", []), 1):
        blocks[f"row{i}"] = ('<div class="rows"><div class="row">' f'<div class="who">{esc(r["who"])}{("<span class=when>" + esc(r["when"]) + "</span>") if r.get("when") else ""}</div>'
                             f'<div class="said">{marked(r["text"])}</div></div></div>')
    p = spec["pairs"]
    top = max(b["value"] for ln in p["lines"] for b in ln["bars"])
    lines = ""
    for ln in p["lines"]:
        rows = ""
        for b in ln["bars"]:
            bar = (f'<span class="bar {"acc" if b["co"] == "Anthropic" else "grey"}" style="width:{100 * b["value"] / top:.4f}%"></span>') if b["value"] else ""
            rows += (f'<div class="prow"><span class="pname">{esc(b["co"])}</span><span class="ptrack" data-line="{ln["key"]}" data-co="{esc(b["co"])}" data-value="{b["value"]}">{bar}</span>'
                     f'<span class="pval">{esc(b["text"])}</span></div>')
        lines += f'<div class="pline"><div class="plab">{esc(ln["label"])}</div><div class="pnote">{esc(ln["note"])}</div>{rows}</div>'
    blocks["pairs"] = f'<div class="pairs"><p class="bhead">{esc(p["head"])}</p>{lines}</div>'
    blocks["num"] = (f'<div class="numrow"><div class="bar0"></div><div class="numcol"><div class="num">{esc(spec["number"])}</div>'
                     f'<div class="numlabel">{esc(spec["number_label"])}</div></div></div>')
    blocks["note"] = f'<p class="note">{esc(spec["note"])}</p>'
    body = "".join(blocks[k] for k in spec["order"])
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec.get("foot_small", []))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker"><span>{esc(spec["kicker"])}</span></div><h1>{h}</h1>{body}{foots}</div>'
            '<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{const c=document.getElementById("card");'
            'const bad=[...document.querySelectorAll(".num,.kicker span,.pval,.pname")].filter(e=>e.scrollWidth>e.clientWidth+1).length;'
            'const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");'
            'const bars=[...document.querySelectorAll(".ptrack")].map(t=>{const r=t.getBoundingClientRect(),b=t.querySelector(".bar");const bw=b?b.getBoundingClientRect().width:0;'
            'return [t.dataset.line,t.dataset.co,t.dataset.value,r.left,r.top+r.height/2,r.width,bw].join(",")}).join("|");'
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
    htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, spec.get("fonts_dir", "build/fonts")))
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)   # the browser's scratch profile
    try:
        r = chrome(["--dump-dom", f"--window-size={W},1600", htmlp.as_uri()], profile)
        m = re.search(r"<title>H=(\d+);BAD=(\d+);FONTS=([^;<]*);BARS=([^<]*)</title>", r.stdout)
        if not m:
            print("could not measure the card:", r.stderr[-400:], file=sys.stderr); return 1
        hgt, bad, fonts = int(m.group(1)), int(m.group(2)), m.group(3)
        bars = [x.split(",") for x in m.group(4).split("|") if x]
        with open(out.parent / "record" / "bars_drawn.tsv", "w", encoding="utf-8") as fh:
            fh.write("line\tcompany\tvalue\ttrack_left_px\tbar_middle_y_px\ttrack_width_px\tbar_width_px\n")
            for ln, co, v, l, y, tw, bw in bars:
                fh.write(f"{ln}\t{co}\t{v}\t{float(l) * SCALE:.2f}\t{float(y) * SCALE:.2f}\t{float(tw) * SCALE:.2f}\t{float(bw) * SCALE:.2f}\n")
        r2 = chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{hgt}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
        if not out.with_suffix(".png").exists():
            print("no picture written:", r2.stderr[-400:], file=sys.stderr); return 1
    finally:
        shutil.move(profile, profile + ".done")   # the scratch profile is left in the temporary folder
    ratio = hgt / W
    ok_fonts = "newsreader" in fonts and "inter" in fonts
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(hgt * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); "
          f"boxes overflowing {bad}; fonts loaded: {fonts or 'NONE'}")
    return 0 if ratio <= MAX_RATIO and bad == 0 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
