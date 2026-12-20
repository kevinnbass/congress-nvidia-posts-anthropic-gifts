#!/usr/bin/env python3
"""Draw a 3000-pixel card from the roster, bill records and hearing excerpts.

    python3 -I -B build/build_card.py build/spec.json figure

The page loads the two typefaces in build/fonts and the full referral crop alongside
the page. Each mark follows the committee roster in order. Its fill identifies
cosponsors. A tick identifies the chair and the ranking member. Four excerpts
give the exchange in order, with Lutnick’s words in a heavier weight. The dates
sit along an evenly spaced line. The lower panel holds the two dated statements,
the original page detail and the sources.

Chrome draws the page and records the position, fill and tick of each mark
in record/marks_drawn.tsv. CARD_SCRATCH can specify a browser profile folder.
"""
import html, importlib.util, json, os, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

LOOK = {"paper": "#faf9f5", "ink": "#141413", "ink2": "#4a4843", "muted": "#77736a", "hair": "#e1dcd0", "accent": "#c96442",
        "accent_text": "#9a3e20", "bar_grey": "#b9b3a6", "highlight": "#f3d9cf"}
W, SCALE, MAX_RATIO = 1200, 2.5, 1.25

CSS = """
@font-face{font-family:newsreader;src:url(FONTDIR/newsreader.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:inter;src:url(FONTDIR/inter.woff2) format('woff2');font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0;background:PAPER}
body{width:1200px;font-family:inter,sans-serif;color:INK;-webkit-font-smoothing:antialiased}
.card{width:1200px;padding:24px 47px 22px;letter-spacing:-.015em}
.kicker{font-weight:600;font-size:28px;letter-spacing:1.8px;color:MUTED;text-transform:uppercase;padding-bottom:12px;border-bottom:2px solid HAIR;white-space:nowrap}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.04;letter-spacing:-.022em;margin:18px 0 0}
h1 .ink{color:INK}
h1 .accent{color:ACCENT_TEXT}
.rows{margin-top:10px;border-top:2px solid HAIR}
.row{display:grid;grid-template-columns:265px minmax(0,1fr);column-gap:21px;align-items:baseline;padding:7px 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.18;letter-spacing:-.018em;white-space:nowrap;color:INK2}
.when{display:block;font-weight:500;letter-spacing:-.02em;color:INK2;margin-top:5px;white-space:normal}
.said{font-size:ROWPXpx;line-height:1.19;font-weight:400;letter-spacing:-.019em;text-wrap:balance}
.row.heavy .said{font-weight:600}
.said .hl{background:HIGHLIGHT;white-space:nowrap}
.chead{font-weight:600;font-size:30px;line-height:1.18;color:INK2;margin:3px 0 0}
.marks{display:flex;justify-content:space-between;padding:10px 0 1px}
.m{display:flex;flex-direction:column;align-items:center;width:36px}
.mk{display:block;width:36px;height:36px;border-radius:50%;border:4px solid ACCENT}
.mk.co{background:ACCENT}
.mk.no{background:transparent;border-color:BAR_GREY}
.tick{display:block;width:6px;height:16px;margin-top:5px;background:INK}
.tick.off{visibility:hidden}
.legend{font-size:28px;line-height:1.19;color:INK;font-weight:500;letter-spacing:-.017em}
.lg{display:flex;align-items:baseline;gap:12px;margin-top:3px}
.sw{display:inline-block;flex:none;width:24px;height:24px;border-radius:50%;border:4px solid ACCENT;position:relative;top:3px}
.sw.co{background:ACCENT}
.sw.no{background:transparent;border-color:BAR_GREY}
.swt{display:inline-block;flex:none;width:6px;height:22px;background:INK;margin:0 9px 0 30px;position:relative;top:3px}
.numrow{display:flex;align-items:stretch;gap:22px;margin:13px 0 0}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPXpx;line-height:.98;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT;align-self:center;flex:none;transform:translateY(.08em)}
.numlabel{font-size:LABELPXpx;line-height:1.18;color:INK;align-self:center;font-weight:600;letter-spacing:-.015em;text-wrap:balance}
.flow{margin-top:8px}
.track{position:relative;height:28px}
.line{position:absolute;left:12.5%;right:12.5%;top:12px;height:4px;background:BAR_GREY}
.pts{position:absolute;inset:0;display:grid;grid-template-columns:repeat(4,1fr)}
.pt{justify-self:center;width:28px;height:28px;border-radius:50%;background:INK2;position:relative}
.pt.acc{background:ACCENT}
.plabs{display:grid;grid-template-columns:25% 75%;margin:4px 0;align-items:end}
.plabs.bot{grid-template-columns:75% 25%;align-items:start}
.nb{white-space:nowrap}
.pl{font-size:28px;line-height:1.17;letter-spacing:-.018em;text-align:center;color:INK;text-wrap:balance}
.pd{display:block;font-weight:700}
.pd.acc{color:ACCENT_TEXT}
.note{font-size:LABELPXpx;line-height:1.19;color:INK;margin:10px 0 0;padding-top:10px;border-top:2px solid HAIR;font-weight:500;letter-spacing:-.017em;text-wrap:pretty}
.note strong{font-weight:650}
.crop{display:contents}
.crop img{display:block;width:100%;height:auto;margin-top:10px;margin-bottom:7px}
.cropcap{display:inline;font-size:30px;line-height:1.18;color:INK2;margin:4px 0 0;font-weight:600}
.foots{display:inline;font-size:29px;line-height:1.18;letter-spacing:-.02em;color:INK2;margin:4px 0 0 18px;padding-left:18px;border-left:2px solid HAIR}
"""

MEASURE = r"""<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{
const c=document.getElementById("card");
const lines=e=>{if(!e)return 0;const r=document.createRange();r.selectNodeContents(e);const m=[...r.getClientRects()].filter(x=>x.width>0).map(x=>(x.top+x.bottom)/2).sort((a,b)=>a-b);let n=0,last=-1e9;for(const y of m){if(y-last>16){n++;last=y;}}return n;};
const rects=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width>0);};
const footer=[...document.querySelectorAll(".cropcap,.foots")];
const outside=footer.filter(e=>lines(e)!==1||rects(e).some(r=>r.left<0||r.right>c.clientWidth)).length;
const bad=outside+[...document.querySelectorAll(".num,.kicker,h1,.row,.said,.who,.when,.chead,.lg,.numlabel,.pl,.note,.cropcap,.foots")].filter(e=>e.scrollWidth>e.clientWidth+1).length+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length+(lines(document.querySelector(".num"))>1?1:0);
const kl=lines(document.querySelector(".kicker"));
const h1=document.querySelector("h1"),ac=document.querySelector("h1 .accent"),ink=document.querySelector("h1 .ink");
let ah=0;if(h1&&ac&&ink){const a=rects(ac)[0],i=rects(ink),l=h1.getBoundingClientRect();ah=(a&&i.length&&Math.abs(a.left-l.left)<=1&&a.top>i[i.length-1].top+1)?1:0;}
const mk=[...document.querySelectorAll(".mk")];
const shape=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return [Math.round(r.width*10),Math.round(r.height*10),s.borderTopWidth,s.borderRadius,s.display].join("/");};
const alike=new Set(mk.map(shape)).size===1?1:0;
const rows=[...document.querySelectorAll(".row")];
const ralike=new Set(rows.map(e=>{const s=getComputedStyle(e.querySelector(".said"));return s.fontSize+"/"+getComputedStyle(e).gridTemplateColumns;})).size===1?1:0;
const pts=[...document.querySelectorAll(".pt")].map(e=>{const r=e.getBoundingClientRect();return Math.round((r.left+r.width/2)*100)/100;});
const marks=mk.map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect(),k=e.parentElement.querySelector(".tick");return [e.dataset.n,e.dataset.co,s.backgroundColor.replace(/ /g,""),s.borderTopColor.replace(/ /g,""),getComputedStyle(k).visibility,Math.round(r.left*100)/100,Math.round(r.top*100)/100].join("~")}).join("|");
const small=[...document.querySelectorAll("#card *")].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<28).length;
const nbb=[...document.querySelectorAll(".nb")].filter(e=>lines(e)>1).length;
const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");
document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";KL="+kl+";AH="+ah+";ALIKE="+alike+";NMARKS="+mk.length+";RALIKE="+ralike+";SMALL="+small+";PTS="+pts.join(",")+";NB="+nbb+";FONTS="+f+";MARKS="+marks;}));</script>"""
TITLE_RE = r"<title>H=(\d+);BAD=(\d+);KL=(\d+);AH=(\d+);ALIKE=(\d+);NMARKS=(\d+);RALIKE=(\d+);SMALL=(\d+);PTS=([^;]*);NB=(\d+);FONTS=([^;]*);MARKS=([^<]*)</title>"
NOBREAK = re.compile(r"(?:Jan\.|Feb\.|Mar\.|Apr\.|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}|(?:H\.R\.|S\.) \d+|\d+ (?:to|of) \d+|Sec\. [0-9a-z()]+|"
                     r"Sen\. [A-Z][a-z]+|Kevin Cramer|Howard Lutnick|Cortez Masto|Blunt Rochester|Tim Scott|Federal Register|Chip Security Act|Senate Banking|\d+–\d+|“[^”]{1,36}”")


def esc(t):
    out, k = [], 0
    for m in NOBREAK.finditer(t):
        out += [html.escape(t[k:m.start()], quote=False), f'<span class="nb">{html.escape(m.group(0), quote=False)}</span>']; k = m.end()
    return "".join(out + [html.escape(t[k:], quote=False)])


def marked(t):
    return "".join(f'<span class="hl">{esc(p)}</span>' if i % 2 else esc(p) for i, p in enumerate(re.split(r"\[\[(.*?)\]\]", t)))


def load_mk():
    sp = importlib.util.spec_from_file_location("make_record", Path(__file__).resolve().parent / "make_record.py")
    mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    return mk


def page(spec, fontdir, roster):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]), ("INK", LOOK["ink"]),
                 ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_GREY", LOOK["bar_grey"]), ("HIGHLIGHT", LOOK["highlight"])):
        css = css.replace(k, v)
    css = (css.replace("HEADPX", f"{spec['head_px']}px").replace("NUMPX", str(spec["num_px"])).replace("ROWPX", str(spec["row_px"])).replace("LABELPX", str(spec["label_px"])))
    h = "<br>".join(f'<span class="{"accent" if k == "accent" else "ink"}">{esc(t)}</span>' for t, k in spec["headline"])
    rows = "".join(f'<div class="row{" heavy" if r.get("heavy") else ""}"><div class="who">{esc(r["who"])}' + (f'<span class="when">{esc(r["when"])}</span>' if r.get("when") else "") + '</div>'
                   f'<div class="said">{marked(r["text"])}</div></div>' for r in spec["rows"])
    marks = "".join(f'<span class="m"><span class="mk {"co" if r["cosponsor"] == "yes" else "no"}" data-n="{r["n"]}" data-co="{r["cosponsor"]}"></span>'
                    f'<span class="tick{"" if r["role"] else " off"}"></span></span>' for r in roster)
    ct = spec["count"]; L = ct["legend"]
    count = (f'<div class="marks">{marks}</div><div class="legend">'
             f'<div class="lg"><span class="sw co"></span><span>{esc(L[0])}</span></div>'
             f'<div class="lg"><span class="sw no"></span><span>{esc(L[1])}</span><span class="swt"></span><span>{esc(L[2])}</span></div></div>')
    num = f'<div class="numrow"><div class="bar0"></div><div class="num">{esc(spec["number"])}</div><div class="numlabel">{esc(spec["number_label"])}</div></div>'
    P = spec["flow"]["points"]
    sentences = re.split(r"(?<=[a-z]\.) (?=[A-Z] )", spec["note"], maxsplit=1)
    note = f'<strong>{esc(sentences[0])}</strong>' + "".join(f' <br>{esc(t)}' for t in sentences[1:])

    lab = lambda i, p: f'<div class="pl p{i}"><span class="pd{" acc" if p.get("accent") else ""}">{esc(p["date"])}</span>{esc(p["what"])}</div>'
    flow = ('<div class="flow"><div class="plabs top">' + "".join(lab(i, p) for i, p in enumerate(P, 1) if i % 2) + '</div><div class="track"><span class="line"></span><div class="pts">'
            + "".join(f'<span class="pt{" acc" if p.get("accent") else ""}"></span>' for p in P) + '</div></div><div class="plabs bot">'
            + "".join(lab(i, p) for i, p in enumerate(P, 1) if not i % 2) + f'</div><p class="note">{note}</p></div>')
    crops = "".join(f'<div class="crop"><img src="{esc(c["image"])}" alt=""><p class="cropcap">{esc(c["caption"])}</p></div>' for c in spec["crops"])
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec["foot_small"])
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker">{esc(spec["kicker"])}</div><h1>{h}</h1><p class="chead">{esc(ct["head"])}</p>{num}{count}<div class="rows">{rows}</div>{flow}{crops}{foots}</div>'
            + MEASURE + "</body></html>")


def chrome(args, profile):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--hide-scrollbars", f"--user-data-dir={profile}",
           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def measure(htmlp):
    """Read the page dimensions and the location of each mark in Chrome."""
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
    d = {k: int(m.group(i + 1)) for i, k in enumerate(["H", "BAD", "KL", "AH", "ALIKE", "NMARKS", "RALIKE", "SMALL"])}
    d["PTS"] = [float(x) for x in m.group(9).split(",") if x]
    d["NB"] = int(m.group(10))
    d["FONTS"] = m.group(11)
    d["MARKS"] = [x.split("~") for x in m.group(12).split("|") if x]
    return d


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    mk = load_mk()
    spec = mk.resolved_spec() if Path(argv[0]).resolve() == (mk.HERE / "build" / "spec.json").resolve() else json.loads(Path(argv[0]).read_text())
    roster = mk.joined()
    out = Path(argv[1]).resolve(); htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, spec.get("fonts_dir", "build/fonts"), roster), encoding="utf-8")
    d = measure(htmlp)
    if not d:
        print("could not measure the card", file=sys.stderr); return 1
    with open(out.parent / "record" / "marks_drawn.tsv", "w", encoding="utf-8") as fh:
        fh.write("n\tcosponsor_drawn\tfill\tborder\ttick\tleft_px\ttop_px\n")
        for n, co, fill, border, tick, l, t in d["MARKS"]:
            fh.write(f"{n}\t{co}\t{fill}\t{border}\t{'yes' if tick == 'visible' else 'no'}\t{float(l) * SCALE:.2f}\t{float(t) * SCALE:.2f}\n")
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        capture = chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{d['H']}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".used")
    if capture.returncode or not out.with_suffix(".png").exists():
        print("no picture written", file=sys.stderr); return 1
    with out.with_suffix(".png").open("rb") as fh:
        width, height = struct.unpack(">II", fh.read(24)[16:24])
    ratio = height / width
    gaps = [round(b - a, 1) for a, b in zip(d["PTS"], d["PTS"][1:])]
    ok_fonts = "newsreader" in d["FONTS"] and "inter" in d["FONTS"]
    print(f"{out.with_suffix('.png').name}: {width} x {height} px; height/width {ratio:.4f} (limit {MAX_RATIO}); boxes overflowing {d['BAD']}; "
          f"kicker lines {d['KL']}; title's accent at a line's head {'yes' if d['AH'] else 'no'}; marks drawn alike {'yes' if d['ALIKE'] else 'no'} ({d['NMARKS']} marks); "
          f"rows drawn alike {'yes' if d['RALIKE'] else 'no'}; text under 28 px {d['SMALL']}; unbreakable spans broken {d['NB']}; points' gaps {gaps}; fonts loaded: {d['FONTS'] or 'NONE'}")
    return 0 if width == W * SCALE and ratio <= MAX_RATIO and d["BAD"] == 0 and d["KL"] == 1 and d["AH"] == 1 and d["ALIKE"] == 1 and d["RALIKE"] == 1 and d["SMALL"] == 0 and d["NB"] == 0 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
