#!/usr/bin/env python3
"""Draw the card from build/spec.json: paper, ink and one accent colour, Newsreader for the headline and the number, Inter
for the rest; squarish (at most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two font files
in build/fonts/) and <out>.png at 3000 px wide, rendered by headless Google Chrome, then reports the size, the ratio and
whether any text overflowed its box.

    python3 -I -B build/build_card.py build/spec.json figure

The spec: kicker, headline (list of [text, "ink"|"accent"] runs), number, number_label, rows (list of {who, when (optional),
text, witness: true|false}; [[...]] in a text marks the highlighted words), foot_bold, foot_small. The witness's name is
set in the accent colour and the witness's words in a heavier weight; every senator's name is grey. Every colour is in the
one table below. The browser's scratch profile goes to the system's temporary folder, or to the folder named in the
environment variable CARD_SCRATCH.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0", "panel": "#eeebe2",
        "accent": "#c96442", "accent_text": "#9a3e20"}
W = 1200            # CSS pixels; rendered at 2.5 times: 3000 px
SCALE = 2.5
MAX_RATIO = 1.25
FONTS = Path(__file__).resolve().parent / "fonts"

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:50px 54px 46px 54px}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:2.4px;color:MUTED;text-transform:uppercase;padding-bottom:18px;border-bottom:2px solid HAIR}
.kicker .n{color:INK2;letter-spacing:0}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.07;letter-spacing:-0.8px;margin:30px 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.sub{font-size:33px;line-height:1.32;color:INK2;margin:18px 0 0 0}
.numrow{display:flex;align-items:stretch;gap:26px;margin:34px 0 6px 0}
.bar{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPX;line-height:0.95;letter-spacing:-2px;white-space:nowrap}
.numlabel{font-size:LABELPX;line-height:1.28;color:INK;align-self:center;font-weight:500}
.numlabel b{font-weight:700}
.rows{margin-top:26px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0 ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.25;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:MUTED;margin-left:14px}
.said{font-size:ROWPX;line-height:1.28;font-weight:400;margin-top:6px}
.row.witness .said{font-weight:600}
.row.witness .who{color:ACCENT_TEXT}
.said .hl{background:linear-gradient(transparent 62%, #f3d9cf 62%)}
.footb{font-size:31px;line-height:1.3;font-weight:700;margin:24px 0 0 0}
.foots{font-size:28px;line-height:1.3;color:MUTED;margin:10px 0 0 0}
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
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"])):
        css = css.replace(k, v)
    css = css.replace("HEADPX", f"{spec.get('head_px', 62)}px").replace("NUMPX", f"{spec.get('num_px', 150)}px").replace("ROWPX", f"{spec.get('row_px', 37)}px").replace("ROWPAD", str(spec.get("row_pad", 16))).replace("LABELPX", f"{spec.get('label_px', 33)}px")
    h = "".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    rows = "".join(
        f'<div class="row{" witness" if r.get("witness") else ""}"><div class="who">{esc(r["who"])}{("<span class=when>" + esc(r["when"]) + "</span>") if r.get("when") else ""}</div>'
        f'<div class="said">{marked(r["text"])}</div></div>' for r in spec["rows"])
    n = f'<span class="n">{esc(spec["n_of"])}</span>' if spec.get("n_of") else ""
    sub = f'<p class="sub">{marked(spec["sub"])}</p>' if spec.get("sub") else ""
    num = (f'<div class="numrow"><div class="bar"></div><div class="num">{esc(spec["number"])}</div>'
           f'<div class="numlabel">{marked(spec["number_label"]).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")}</div></div>') if spec.get("number") else ""
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec.get("foot_small", []))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker"><span>{esc(spec["kicker"])}</span>{n}</div><h1>{h}</h1>{sub}{num}'
            f'<div class="rows">{rows}</div><p class="footb">{marked(spec["foot_bold"])}</p>{foots}</div>'
            '<script>document.fonts.ready.then(()=>{const c=document.getElementById("card");'
            'const bad=[...document.querySelectorAll(".num,.kicker span")].filter(e=>e.scrollWidth>e.clientWidth+1).length;'
            'const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");'
            'document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";FONTS="+f;});</script></body></html>')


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
          f"boxes overflowing {bad}; fonts loaded: {fonts or 'NONE'}")
    return 0 if ratio <= MAX_RATIO + 0.01 and bad == 0 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
