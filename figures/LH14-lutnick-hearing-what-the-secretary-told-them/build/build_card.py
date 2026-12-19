#!/usr/bin/env python3
"""Draw the card from build/spec.json: paper, ink and one accent colour, Newsreader for the title, the numbers and the
count, Inter for the rest; squarish (at most 1.25 times as tall as wide). Writes <out>.html (self-contained but for the two
font files in build/fonts/) and <out>.png at 3000 px wide, rendered by headless Google Chrome, then reports the size, the
ratio, whether any text overflowed its box, and what the page measures of its own rows.

    python3 -I -B build/build_card.py build/spec.json figure

The spec: kicker; headline (two runs [text, "ink"|"accent"], the second beginning a line of its own); heads (the two grey
column heads); rows (each {clock, who, claimed, number, label, kind, note}: every row drawn with the same classes, one size
and one weight for each kind of cell; a row may carry "weight" only to show a planted fault); count ({statements,
kinds_line, label}); foot_small; sizes and column widths. A row's note (what the record holds beside the statement) stands on a line of its own under the label and
the kind, in ink, at the label's size and weight; a second note ("note2") stands on a line of its own under the first, drawn alike. A
figure with its "-fold", a date ("Nov. 10, 2025"), a dollar figure with its "million" or "billion", and the name "Cortez Masto" are
each set in a span that does not break (class "nb", NB_RE below); the page counts those spans and the lines each takes. Every colour is in the one table below. The browser's scratch profile
goes to the system's temporary folder, or to the folder named in the environment variable CARD_SCRATCH.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0",
        "accent": "#c96442", "accent_text": "#9a3e20"}
W = 1200            # CSS pixels; rendered at 2.5 times: 3000 px
SCALE = 2.5
MAX_RATIO = 1.25
NB_RE = re.compile(r"\d+-fold|\$[\d.,]+ (?:million|billion)|(?:Jan|Feb|Aug|Sept|Oct|Nov|Dec)\. \d{1,2}, \d{4}"
                   r"|(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}|Cortez Masto")

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:CARDPAD}
.kicker{display:flex;justify-content:space-between;font-weight:600;font-size:28px;letter-spacing:1px;color:MUTED;text-transform:uppercase;padding-bottom:8px;border-bottom:2px solid HAIR}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.04;letter-spacing:-0.6px;margin:12px 0 0 0}
h1 .accent{color:ACCENT_TEXT}
.grid{display:grid;grid-template-columns:COLS;column-gap:GAPpx}
.heads{margin-top:12px;padding-bottom:4px;border-bottom:2px solid HAIR}
.head{font-weight:600;font-size:28px;LH;color:MUTED}
.row{padding:ROWPADpx 0;border-bottom:2px solid HAIR;align-items:start}
.left{display:block}
.clock{font-weight:700;font-size:28px;LH;font-variant-numeric:tabular-nums;color:INK2}
.who{font-weight:400;font-size:28px;LH;color:MUTED}
.claimed{font-family:newsreader,serif;font-weight:500;font-size:CLAIMPXpx;line-height:1.16;color:INK}
.right{display:block}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPXpx;line-height:1.0;letter-spacing:-0.5px;white-space:nowrap;color:ACCENT_TEXT;border-left:6px solid ACCENT;padding-left:10px;margin-right:4px}
.label{font-weight:500;font-size:28px;LH;color:INK}
.kind{font-weight:400;font-size:28px;LH;color:MUTED}
.note{display:block;font-weight:500;font-size:28px;LH;color:INK}
.nb{white-space:nowrap}
.count{display:block;margin-top:10px;padding-bottom:8px;border-bottom:2px solid HAIR}
.cfig{font-family:newsreader,serif;font-weight:650;font-size:COUNTPXpx;line-height:1.05;white-space:nowrap;color:INK}
.cfig .cn{color:ACCENT_TEXT}
.clabel{font-size:28px;line-height:1.15;color:MUTED}
.ckinds{font-size:28px;LH;color:INK2;padding-top:2px}
.foots{font-size:28px;LH;color:MUTED;margin:8px 0 0 0}
"""

MEASURE = r"""
<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{
const c=document.getElementById("card");
const lines=e=>{if(!e)return 0;const r=document.createRange();r.selectNodeContents(e);const m=[...r.getClientRects()].filter(x=>x.width>0).map(x=>(x.top+x.bottom)/2).sort((a,b)=>a-b);let n=0,last=-1e9;for(const y of m){if(y-last>16){n++;last=y;}}return n;};
const rects=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width>0);};
const bad=[...document.querySelectorAll(".num,.kicker span,.cfig")].filter(e=>e.scrollWidth>e.clientWidth+1).length
 +[...document.querySelectorAll(".row > *")].filter(e=>e.scrollWidth>e.clientWidth+1).length+[...document.querySelectorAll(".num")].filter(e=>lines(e)>1).length;
const kl=lines(document.querySelector(".kicker span"));
const h1=document.querySelector("h1"),ac=document.querySelector("h1 .accent"),ink=document.querySelector("h1 .ink");
let ah=0;if(h1&&ac&&ink){const a=rects(ac)[0],i=rects(ink),l=h1.getBoundingClientRect();ah=(a&&i.length&&Math.abs(a.left-l.left)<=1&&a.top>i[i.length-1].top+1)?1:0;}
const sig=e=>{if(!e)return "-";const s=getComputedStyle(e);return [s.fontFamily,s.fontSize,s.fontWeight,s.color,s.lineHeight].join("/");};
const rows=[...document.querySelectorAll(".row")];
const sigs=new Set(rows.map(r=>[r.className,getComputedStyle(r).paddingTop,getComputedStyle(r).paddingBottom,getComputedStyle(r).gridTemplateColumns,...[".left",".right",".clock",".who",".claimed",".num",".label",".kind"].map(q=>sig(r.querySelector(q)))].join("|")));
const nsigs=new Set([...document.querySelectorAll(".row .note")].map(sig));
const alike=(sigs.size===1&&nsigs.size<=1)?1:0;
const mx=q=>Math.max(0,...rows.map(r=>lines(r.querySelector(q))));
const rl=rows.map(r=>[".left",".label",".right"].map(q=>lines(r.querySelector(q))).join(",")+":"+Math.round(r.getBoundingClientRect().height)).join(" ");
const px=e=>parseFloat(getComputedStyle(e).fontSize),fw=e=>parseInt(getComputedStyle(e).fontWeight);
const notes=[...document.querySelectorAll(".row .note")];
const nbad=notes.filter(n=>{const r=n.closest(".row"),k=r.querySelector(".kind"),l=r.querySelector(".label");if(!k||!l)return true;const kr=rects(k),nr=rects(n);if(!kr.length||!nr.length)return true;
 const mid=x=>(x.top+x.bottom)/2,ownline=mid(nr[0])>mid(kr[kr.length-1])+16&&Math.abs(n.getBoundingClientRect().left-r.querySelector(".right").getBoundingClientRect().left)<=1;
 return !(ownline&&px(n)>=px(l)&&fw(n)>=fw(l)&&getComputedStyle(n).color==="rgb(20, 20, 19)");}).length;
const nbs=[...document.querySelectorAll(".nb")],nbbad=nbs.filter(e=>lines(e)>1).length;
const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");
document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";KL="+kl+";AH="+ah+";ALIKE="+alike+";NROWS="+rows.length+";WHO="+mx(".who")+";CLAIMED="+mx(".left")+";LABEL="+mx(".label")+";ROWS="+rl+";NOTES="+notes.length+";NOTEBAD="+nbad+";NB="+nbs.length+";NBBAD="+nbbad+";FONTS="+f;}));</script>"""

TITLE_RE = r"<title>H=(\d+);BAD=(\d+);KL=(\d+);AH=(\d+);ALIKE=(\d+);NROWS=(\d+);WHO=(\d+);CLAIMED=(\d+);LABEL=(\d+);ROWS=([^;]*);NOTES=(\d+);NOTEBAD=(\d+);NB=(\d+);NBBAD=(\d+);FONTS=([^<]*)</title>"


def esc(t):
    return html.escape(t, quote=False)


def nb(t):
    """The text escaped, each run of NB_RE set in a span that does not break."""
    out, i = "", 0
    for m in NB_RE.finditer(t):
        out += esc(t[i:m.start()]) + f'<span class="nb">{esc(m.group(0))}</span>'
        i = m.end()
    return out + esc(t[i:])


def page(spec, fontdir):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]),
                 ("INK", LOOK["ink"]), ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"])):
        css = css.replace(k, v)
    css = (css.replace("HEADPX", f"{spec['head_px']}px").replace("NUMPX", str(spec["num_px"])).replace("CLAIMPX", str(spec["claim_px"]))
           .replace("COUNTPX", str(spec["count_px"])).replace("ROWPAD", str(spec["row_pad"])).replace("COLS", spec["cols"]).replace("LH;", f"line-height:{spec.get('line_height', 1.2)};").replace("GAP", str(spec["gap"])).replace("CARDPAD", spec.get("card_pad", "30px 50px 24px 50px")))
    h = "<br>".join(f'<span class="{"accent" if kind == "accent" else "ink"}">{esc(text)}</span>' for text, kind in spec["headline"])
    heads = f'<div class="grid heads"><div class="head">{esc(spec["heads"][0])}</div><div class="head">{esc(spec["heads"][1])}</div></div>'
    rows = ""
    for r in spec["rows"]:
        wt = f' style="font-weight:{r["weight"]}"' if r.get("weight") else ""
        rows += (f'<div class="grid row"><div class="left"><span class="clock">{esc(r["clock"])}</span> <span class="who">{nb(r["who"])}</span> '
                 f'<span class="claimed"{wt}>{nb(r["claimed"])}</span></div>'
                 f'<div class="right"><span class="num">{nb(r["number"])}</span> <span class="label">{nb(r["label"])}</span>'
                 f' <span class="kind">· {nb(r["kind"])}</span>' + (f'<div class="note">{nb(r["note"])}</div>' if r.get("note") else "")
                 + (f'<div class="note">{nb(r["note2"])}</div>' if r.get("note2") else "") + '</div></div>')
    c = spec["count"]
    count = (f'<div class="count"><div><span class="cfig"><span class="cn">{esc(c["statements"])}</span> statements</span> '
             f'<span class="clabel">{nb(c["label"])}</span></div><div class="ckinds">{nb(c["kinds_line"])}</div></div>')
    foots = "".join(f'<p class="foots">{nb(x)}</p>' for x in spec.get("foot_small", []))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker"><span>{nb(spec["kicker"])}</span></div><h1>{h}</h1>{heads}'
            f'<div class="rows">{rows}</div>{count}{foots}</div>' + MEASURE + '</body></html>')


def chrome(args, profile):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def measure(htmlp):
    """Open the page in headless Chrome at the card's width and return what the page measures of itself (a dict), or None."""
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        r = chrome(["--dump-dom", f"--window-size={W},1600", Path(htmlp).resolve().as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".used")   # the scratch profile is left in the temporary folder, its name ending ".used"
    m = re.search(TITLE_RE, r.stdout)
    if not m:
        return None
    keys = ["H", "BAD", "KL", "AH", "ALIKE", "NROWS", "WHO", "CLAIMED", "LABEL"]
    d = {k: int(m.group(i + 1)) for i, k in enumerate(keys)}
    d["ROWS"], d["NOTES"], d["NOTEBAD"], d["NB"], d["NBBAD"], d["FONTS"] = m.group(10), int(m.group(11)), int(m.group(12)), int(m.group(13)), int(m.group(14)), m.group(15)
    return d


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    spec = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    out = Path(argv[1]).resolve()
    htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, spec.get("fonts_dir", "build/fonts")), encoding="utf-8")
    d = measure(htmlp)
    if not d:
        print("could not measure the card", file=sys.stderr); return 1
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{d['H']}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".used")
    if not out.with_suffix(".png").exists():
        print("no picture written", file=sys.stderr); return 1
    ratio = d["H"] / W
    ok_fonts = "newsreader" in d["FONTS"] and "inter" in d["FONTS"]
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(d['H'] * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); "
          f"boxes overflowing {d['BAD']}; kicker lines {d['KL']}; title's accent at a line's head {'yes' if d['AH'] else 'no'}; "
          f"rows drawn alike {'yes' if d['ALIKE'] else 'no'} ({d['NROWS']} rows); most lines: who {d['WHO']}, who and claimed {d['CLAIMED']}, number and label {d['LABEL']}; "
          f"notes {d['NOTES']}, not on a line of their own in ink at the label's size and weight {d['NOTEBAD']}; "
          f"spans that do not break {d['NB']}, broken {d['NBBAD']}; "
          f"per row left,label,right lines:height {d['ROWS']}; fonts loaded: {d['FONTS'] or 'NONE'}")
    good = ratio <= MAX_RATIO and d["BAD"] == 0 and d["KL"] == 1 and d["AH"] == 1 and d["ALIKE"] == 1 and d["CLAIMED"] <= 4 and d["LABEL"] <= 4 and d["NOTEBAD"] == 0 and d["NBBAD"] == 0 and ok_fonts
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
