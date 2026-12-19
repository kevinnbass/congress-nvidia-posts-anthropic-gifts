#!/usr/bin/env python3
"""Draw the card from build/spec.json (every {name} filled by build/make_record.py from the held files): paper, ink and one
accent colour, Newsreader for the title and the number, Inter for the rest; squarish (at
most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two font files in build/fonts/ and the two
crops beside it) and <out>.png at 3000 px wide, rendered by headless Google Chrome, and reports the size, the ratio and what
the page measures of itself.

    python3 -I -B build/build_card.py build/spec.json figure

Blocks between the title and the foot: the two posts (two rows drawn alike: the senator's name, the day, the sentence); the
flow (two columns side by side with an arrow between them, each a head in capitals, the bill's words typeset large with the
word the column turns on under the pink tint, and an enlarged detail of the matching line in the marked original page); the number
with its label and, in ink at the label's size, the line that bounds the card. The browser's scratch profile goes to the
system's temporary folder, or to the folder named in the environment variable CARD_SCRATCH.
"""
import html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0", "accent": "#c96442",
        "accent_text": "#9a3e20", "highlight": "#f3d9cf"}
W, SCALE, MAX_RATIO = 1200, 2.5, 1.25

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:32px 54px 27px;letter-spacing:-.012em}
.kicker{font-weight:600;font-size:28px;letter-spacing:.2px;color:INK2;padding-bottom:14px;border-bottom:2px solid HAIR;white-space:nowrap}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.06;letter-spacing:-.022em;margin:22px 0 0}
h1 .ink{color:INK;display:block;text-wrap:balance}
h1 br{display:none}
h1 .accent{color:ACCENT_TEXT}
.rows{margin-top:17px;border-top:2px solid HAIR}
.row{padding:13px 0 14px;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.28;letter-spacing:.8px;text-transform:uppercase;color:INK2;display:flex;align-items:baseline}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:INK2;margin-left:14px}
.rnote{font-weight:500;letter-spacing:0;text-transform:none;margin-left:auto;color:INK2}
.said{font-size:ROWPXpx;line-height:1.18;letter-spacing:-.023em;font-weight:500;margin-top:6px;color:INK}
.flow{display:grid;grid-template-columns:minmax(0,1fr) 56px minmax(0,1fr);margin-top:16px;align-items:stretch}
.col{display:flex;flex-direction:column;gap:12px;min-width:0}
.fhead{font-weight:700;font-size:28px;line-height:1.25;letter-spacing:.45px;color:INK2;white-space:nowrap;border-bottom:2px solid HAIR;padding-bottom:9px}
.fsaid{font-size:SAIDPXpx;line-height:1.21;font-weight:500;color:INK;letter-spacing:-.019em;text-wrap:pretty}
.fsaid .hl{background:HIGHLIGHT;white-space:nowrap;font-weight:700}
.fsmall{font-size:28px;line-height:1.24;letter-spacing:-.014em;color:INK;text-wrap:pretty}
.unbroken{white-space:nowrap}
.newline{display:block;margin-top:10px;text-wrap:balance}
.arrow{font-size:38px;line-height:1;color:INK2;text-align:center}
.source{margin-top:auto}
.zoom{overflow:hidden;background:white;height:56px;position:relative}
.zoom img{position:absolute;display:block;max-width:none;height:auto}
.cropcap{font-size:28px;line-height:1.23;color:INK2;margin:7px 0 0}
.numrow{display:flex;align-items:stretch;gap:22px;margin:19px 0 0;padding-top:17px;border-top:2px solid HAIR}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPXpx;line-height:1;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT;flex:none;align-self:center}
.numtext{display:flex;flex-direction:column;justify-content:center;gap:8px}
.numlabel{font-size:LABELPXpx;line-height:1.2;color:INK;font-weight:600;text-wrap:balance}
.bound{font-size:LABELPXpx;line-height:1.2;color:INK;font-weight:500;text-wrap:balance}
.foots{text-wrap:balance;font-size:28px;line-height:1.22;color:INK2;margin:17px 0 0;padding-top:12px;border-top:2px solid HAIR}
"""

MEASURE = r"""<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{
const c=document.getElementById("card");
const lines=e=>{if(!e)return 0;const r=document.createRange();r.selectNodeContents(e);const m=[...r.getClientRects()].filter(x=>x.width>0).map(x=>(x.top+x.bottom)/2).sort((a,b)=>a-b);let n=0,last=-1e9;for(const y of m){if(y-last>16){n++;last=y;}}return n;};
const rects=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width>0);};
const bad=[...document.querySelectorAll(".num,.kicker,.said,.who,.fhead,.fsaid,.fsmall,.numlabel,.bound,.cropcap,.foots,h1")].filter(e=>e.scrollWidth>e.clientWidth+1).length+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length+(lines(document.querySelector(".num"))>1?1:0);
const kl=lines(document.querySelector(".kicker"));
const h1=document.querySelector("h1"),ac=document.querySelector("h1 .accent"),ink=document.querySelector("h1 .ink");
let ah=0;if(h1&&ac&&ink){const a=rects(ac)[0],i=rects(ink),l=h1.getBoundingClientRect();ah=(a&&i.length&&Math.abs(a.left-l.left)<=1&&a.top>i[i.length-1].top+1)?1:0;}
const sh=e=>{const s=getComputedStyle(e);return [s.fontFamily,s.fontSize,s.fontWeight,s.color,s.lineHeight].join("/");};
const rows=[...document.querySelectorAll(".row .said")];const alike=(rows.length===2&&new Set(rows.map(sh)).size===1)?1:0;
const cols=[...document.querySelectorAll(".col")].map(e=>Math.round(e.getBoundingClientRect().width));const side=(cols.length===2&&Math.abs(cols[0]-cols[1])<=1&&Math.abs(document.querySelectorAll(".col")[0].getBoundingClientRect().top-document.querySelectorAll(".col")[1].getBoundingClientRect().top)<=1)?1:0;
const small=[...document.querySelectorAll(".card *")].filter(e=>e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<28).length;
const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");
document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";KL="+kl+";AH="+ah+";ALIKE="+alike+";SIDE="+side+";SMALL="+small+";FONTS="+f;}));</script>"""
TITLE_RE = r"<title>H=(\d+);BAD=(\d+);KL=(\d+);AH=(\d+);ALIKE=(\d+);SIDE=(\d+);SMALL=(\d+);FONTS=([^<]*)</title>"


# no line break inside a date, a bill number, a figure and its unit, or a title and a name: the spaces inside them are drawn as no-break spaces
NOBREAK = re.compile(r"\b(?:(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}(?:, \d{4})?|(?:S\.|H\.R\.) \d+|\d+ cosponsors|page \d+|[Ss]ection \d+(?:\([a-z0-9]+\))*|(?:Sen\.|Rep\.) [A-Z][a-z]+)")


def nobreak(t):
    return NOBREAK.sub(lambda m: m.group(0).replace(" ", "\u00a0"), t).replace("§ ", "§\u00a0")


def esc(t):
    return html.escape(nobreak(t), quote=False)


def marked(t):
    """Set the policy sentence after the separate duty to pursue agreements."""
    first, boundary, rest = t.partition(" U.S. policy ")
    return tint(first) + (f' <span class="newline">{tint(boundary.strip() + " " + rest)}</span>' if boundary else "")


def tint(t):
    return "".join(f'<span class="hl">{html.escape(p, quote=False)}</span>' if i % 2
                   else esc(p).replace("mandatory pause", "mandatory\u00a0pause").replace("export controls", "export\u00a0controls")
                   for i, p in enumerate(re.split(r"\[\[(.*?)\]\]", t)))


# Source pixels at 200 dpi in the two unaltered crops from make_pages.py.
# Frame the operative words of page 9 line 6 and page 18 line 22 without
# reflowing the original. Keep both wider crops beside the HTML.
DETAILS = {"crop1.png": (1014, 130, 212, 769), "crop2.png": (1034, 440, 500, 892)}


def detail(f):
    width, x0, y0, x1 = DETAILS[f["crop"]]
    # The two details sit in equal 518-pixel columns, at the same height.
    scale = min(502 / (x1 - x0), 1.02)
    left = (518 - (x0 + x1) * scale) / 2
    top = 28 - (y0 + 29) * scale
    clip = f"clip-path:inset({y0*scale:.3f}px {(width-x1)*scale:.3f}px 0 {x0*scale:.3f}px)"
    style = f"left:{left:.3f}px;top:{top:.3f}px;width:{width * scale:.3f}px;{clip}"
    return (f'<div class="source"><div class="zoom"><img src="{esc(f["crop"])}" style="{style}" alt=""></div>'
            f'<p class="cropcap">{esc(f["caption"])}</p></div>')


def load_mk():
    sp = importlib.util.spec_from_file_location("make_record", Path(__file__).resolve().parent / "make_record.py")
    mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    return mk


def page(spec, fontdir):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]), ("INK", LOOK["ink"]),
                 ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("HIGHLIGHT", LOOK["highlight"])):
        css = css.replace(k, v)
    css = (css.replace("HEADPX", f"{spec['head_px']}px").replace("NUMPX", str(spec["num_px"])).replace("ROWPX", str(spec["row_px"]))
           .replace("SAIDPX", str(spec["said_px"])).replace("LABELPX", str(spec["label_px"])))
    h = "<br>".join(f'<span class="{"accent" if k == "accent" else "ink"}">{esc(t)}</span>' for t, k in spec["headline"])
    rows = "".join(f'<div class="row"><div class="who">{esc(r["who"])}<span class="when">{esc(r["when"])}</span>'
                   f'<span class="rnote">{esc(r["note"])}</span></div><div class="said">{esc(r["text"])}</div></div>'
                   for r in spec["rows"])
    cols = []
    for f in spec["flow"]:
        note = esc(f.get("small", "")).replace("fine-tuning", '<span class="unbroken">fine-tuning</span>')
        cols.append(f'<div class="col"><div class="fhead">{esc(f["head"])}</div><div class="fsaid">{marked(f["said"])}</div>'
                    + (f'<div class="fsmall">{note}</div>' if note else "")
                    + detail(f) + "</div>")
    flow = f'<div class="flow">{cols[0]}<div class="arrow">{esc(spec["arrow"])}</div>{cols[1]}</div>'
    num = (f'<div class="numrow"><div class="bar0"></div><div class="num">{esc(spec["number"])}</div><div class="numtext">'
           f'<div class="numlabel">{esc(spec["number_label"])}</div><div class="bound">{esc(spec["bound"])}</div></div></div>')
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec["foot_small"])
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker">{esc(spec["kicker"])}</div><h1>{h}</h1><div class="rows">{rows}</div>{flow}{num}{foots}</div>' + MEASURE + "</body></html>")


def chrome(args, profile):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def measure(htmlp):
    """Open the page in headless Chrome at the card's width; return what the page measures of itself (a dict), or None."""
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        r = chrome(["--dump-dom", f"--window-size={W},1600", Path(htmlp).resolve().as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".used")
    if r.returncode:
        return None
    m = re.search(TITLE_RE, r.stdout)
    if not m:
        return None
    d = {k: int(m.group(i + 1)) for i, k in enumerate(["H", "BAD", "KL", "AH", "ALIKE", "SIDE", "SMALL"])}
    d["FONTS"] = m.group(8)
    return d


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    mk = load_mk()
    spec = mk.resolved_spec() if Path(argv[0]).resolve() == (mk.HERE / "build" / "spec.json").resolve() else json.loads(Path(argv[0]).read_text())
    out = Path(argv[1]).resolve(); htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, spec.get("fonts_dir", "build/fonts")), encoding="utf-8")
    d = measure(htmlp)
    if not d:
        print("could not measure the card", file=sys.stderr); return 1
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        capture = chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{d['H']}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".used")
    if capture.returncode or not out.with_suffix(".png").exists():
        print("no picture written", file=sys.stderr); return 1
    ratio = d["H"] / W
    ok_fonts = "newsreader" in d["FONTS"] and "inter" in d["FONTS"]
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(d['H'] * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); boxes overflowing {d['BAD']}; "
          f"kicker lines {d['KL']}; title's accent at a line's head {'yes' if d['AH'] else 'no'}; the two rows drawn alike {'yes' if d['ALIKE'] else 'no'}; "
          f"the two columns side by side {'yes' if d['SIDE'] else 'no'}; text under 28 px {d['SMALL']}; fonts loaded: {d['FONTS'] or 'NONE'}")
    return 0 if ratio <= MAX_RATIO and d["BAD"] == 0 and d["KL"] == 1 and d["AH"] == 1 and d["ALIKE"] == 1 and d["SIDE"] == 1 and d["SMALL"] == 0 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
