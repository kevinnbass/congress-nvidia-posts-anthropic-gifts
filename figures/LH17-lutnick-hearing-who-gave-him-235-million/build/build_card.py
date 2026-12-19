#!/usr/bin/env python3
"""Draw the card from build/spec.json (every {name} filled by build/make_record.py from the held files): paper, ink and one
accent colour, Newsreader for the title and the number, Inter for the rest; squarish (at most 1.25 times as tall as wide).
Writes <out>.html (self-contained but for the two font files in build/fonts/ and the crop beside it) and <out>.png at 3000 px
wide, rendered by headless Google Chrome; writes record/bars_drawn.tsv and record/marks_drawn.tsv (where the page drew each bar
and each mark, measured in the page) and reports the size, the ratio and what the page measures of itself.

    python3 -I -B build/build_card.py build/spec.json figure

Blocks between the title and the foot, in the spec's order: row1 (the Secretary's words), bars (three bars on one scale, the
longest value the full track; the enacted bar in the accent colour, the others one grey), roll (one mark a senator of the
roster, in the roster's order, all of one size, in three shapes: a filled accent circle for yea, a filled grey square for
nay, a hollow circle for not voting, the key drawn the same way; a
short ink key mark under the marks of the senators on the subcommittee; then the four lines), num, note, crops. The browser's
scratch profile goes to the system's temporary folder, or to the folder named in the environment variable CARD_SCRATCH.
"""
import html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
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
.card{width:1200px;padding:22px 40px 16px 40px}
.kicker{font-weight:600;font-size:28px;letter-spacing:2.4px;color:MUTED;text-transform:uppercase;padding-bottom:8px;border-bottom:2px solid HAIR;white-space:nowrap}
h1{font-family:newsreader,serif;font-weight:650;font-size:HEADPX;line-height:1.06;letter-spacing:-0.6px;margin:8px 0 0 0}
h1 .ink{color:INK}
h1 .accent{color:ACCENT_TEXT}
.rows{margin-top:6px;border-top:2px solid HAIR}
.row{padding:ROWPADpx 0;border-bottom:2px solid HAIR}
.who{font-weight:700;font-size:28px;line-height:1.25;letter-spacing:0.6px;text-transform:uppercase;color:INK2}
.when{font-weight:500;letter-spacing:0;text-transform:none;color:MUTED;margin-left:14px}
.said{font-size:ROWPXpx;line-height:1.22;font-weight:400;margin-top:4px}
.row.heavy .said{font-weight:600}
.said .hl{background:linear-gradient(transparent 62%, HIGHLIGHT 62%)}
.bhead,.rhead{font-weight:700;font-size:28px;line-height:1.25;color:INK2;margin:0 0 4px 0}
.bars{margin-top:5px}
.brow{display:grid;grid-template-columns:1fr 190px;align-items:center;column-gap:16px;padding:2px 0 3px 0;border-bottom:2px solid HAIR}
.blab{grid-column:1 / 3;font-size:28px;line-height:1.22}
.blabel{font-weight:600;color:INK}
.bdoc{font-weight:400;color:MUTED}
.btrack{display:block;height:30px;position:relative}
.bar{display:block;height:30px}
.bar.grey{background:BAR_GREY}
.bar.acc{background:ACCENT}
.bval{font-size:30px;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.1;color:INK}
.roll{margin-top:6px}
.marks{display:flex;justify-content:space-between;padding:4px 0 2px 0}
.m{display:flex;flex-direction:column;align-items:center;width:38px}
.mk{display:block;width:38px;height:38px;border-radius:50%;border:4px solid BAR_GREY}
.mk.yea{background:ACCENT;border-color:ACCENT}
.mk.nay{background:BAR_GREY;border-color:BAR_GREY;border-radius:3px}
.mk.nv{background:transparent;border-color:BAR_GREY}
.key{display:block;width:30px;height:6px;margin-top:6px;background:INK}
.key.off{visibility:hidden}
.rlines{display:flex;flex-wrap:wrap;column-gap:30px;row-gap:2px;font-size:COUNTPXpx;line-height:1.25;color:INK;font-weight:500;margin-top:4px}
.rl{white-space:nowrap;display:inline-flex;align-items:center;gap:10px}
.sw{display:inline-block;width:24px;height:24px;border-radius:50%;border:4px solid BAR_GREY}
.sw.yea{background:ACCENT;border-color:ACCENT}
.sw.nay{background:BAR_GREY;border-radius:2px}
.sw.nv{background:transparent}
.swk{display:inline-block;width:24px;height:6px;background:INK}
.rsub{font-size:COUNTPXpx;line-height:1.25;color:INK;font-weight:500;margin-top:2px;display:flex;align-items:center;gap:10px}
.numrow{display:flex;align-items:stretch;gap:24px;margin:6px 0 0 0;padding-top:6px;border-top:2px solid HAIR}
.bar0{width:10px;background:ACCENT;flex:none}
.num{font-family:newsreader,serif;font-weight:650;font-size:NUMPXpx;line-height:0.95;letter-spacing:-2px;white-space:nowrap;color:ACCENT_TEXT}
.numlabel{font-size:LABELPXpx;line-height:1.2;color:INK;align-self:center;font-weight:500}
.note{font-size:NOTEPXpx;line-height:1.25;color:INK;font-weight:500;margin:5px 0 0 0}
.crop{margin-top:6px;display:flex;align-items:flex-end;gap:20px}
.crop img{display:block;width:860px;flex:none;border:2px solid HAIR}
.cropcap{font-size:28px;line-height:1.22;color:MUTED;margin:0}
.foots{font-size:28px;line-height:1.22;color:MUTED;margin:6px 0 0 0}
"""

MEASURE = r"""<script>window.addEventListener("load",()=>document.fonts.ready.then(()=>{
const c=document.getElementById("card");
const lines=e=>{if(!e)return 0;const r=document.createRange();r.selectNodeContents(e);const m=[...r.getClientRects()].filter(x=>x.width>0).map(x=>(x.top+x.bottom)/2).sort((a,b)=>a-b);let n=0,last=-1e9;for(const y of m){if(y-last>16){n++;last=y;}}return n;};
const rects=e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width>0);};
const bad=[...document.querySelectorAll(".num,.kicker,.bval,.rl")].filter(e=>e.scrollWidth>e.clientWidth+1).length+[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length+(lines(document.querySelector(".num"))>1?1:0);
const kl=lines(document.querySelector(".kicker"));
const h1=document.querySelector("h1"),ac=document.querySelector("h1 .accent"),ink=document.querySelector("h1 .ink");
let ah=0;if(h1&&ac&&ink){const a=rects(ac)[0],i=rects(ink),l=h1.getBoundingClientRect();ah=(a&&i.length&&Math.abs(a.left-l.left)<=1&&a.top>i[i.length-1].top+1)?1:0;}
const mk=[...document.querySelectorAll(".mk")];
const shape=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return [Math.round(r.width*10),Math.round(r.height*10),s.borderTopWidth,s.borderRadius,s.display].join("/");};
const kind=e=>{const s=getComputedStyle(e),w=e.getBoundingClientRect().width,r=parseFloat(s.borderTopLeftRadius)||0;return (r>=w/2-0.5?"circle":"square")+(s.backgroundColor.replace(/ /g,"")==="rgba(0,0,0,0)"?"-open":"-filled");};
const size=e=>{const r=e.getBoundingClientRect();return [Math.round(r.width*10),Math.round(r.height*10),getComputedStyle(e).borderTopWidth,getComputedStyle(e).display].join("/");};
const byv={};mk.forEach(e=>{(byv[e.dataset.vote]=byv[e.dataset.vote]||new Set()).add(shape(e));});
const kinds={};mk.forEach(e=>{(kinds[e.dataset.vote]=kinds[e.dataset.vote]||new Set()).add(kind(e));});
const alike=(new Set(mk.map(size)).size===1&&Object.values(byv).every(s=>s.size===1))?1:0;
const vk=Object.keys(kinds).sort().map(v=>v+":"+[...kinds[v]].join("/"));
const shapes=new Set(Object.values(kinds).map(s=>[...s].join("/"))).size;
const sws=[...document.querySelectorAll(".sw")];
const keyok=(sws.length===3&&sws.every(e=>kinds[e.dataset.vote]&&kinds[e.dataset.vote].size===1&&[...kinds[e.dataset.vote]][0]===kind(e)))?1:0;
const marks=mk.map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect(),k=e.parentElement.querySelector(".key");return [e.dataset.vote,kind(e),s.backgroundColor.replace(/ /g,""),s.borderTopColor.replace(/ /g,""),getComputedStyle(k).visibility,Math.round(r.left*100)/100,Math.round(r.top*100)/100].join("~")}).join("|");
const bars=[...document.querySelectorAll(".bar")].map(e=>{const r=e.getBoundingClientRect(),t=e.parentElement.getBoundingClientRect();return [e.dataset.value,t.left,r.top+r.height/2,t.width,r.width].join(",")}).join("|");
const f=[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family).join("+");
document.title="H="+Math.ceil(c.getBoundingClientRect().height)+";BAD="+bad+";KL="+kl+";AH="+ah+";ALIKE="+alike+";SHAPES="+shapes+";KEYOK="+keyok+";KINDS="+vk.join(",")+";NMARKS="+mk.length+";FONTS="+f+";BARS="+bars+";MARKS="+marks;}));</script>"""
TITLE_RE = r"<title>H=(\d+);BAD=(\d+);KL=(\d+);AH=(\d+);ALIKE=(\d+);SHAPES=(\d+);KEYOK=(\d+);KINDS=([^;]*);NMARKS=(\d+);FONTS=([^;]*);BARS=([^;]*);MARKS=([^<]*)</title>"


def esc(t):
    return html.escape(t, quote=False)


def marked(t):
    return "".join(f'<span class="hl">{esc(p)}</span>' if i % 2 else esc(p) for i, p in enumerate(re.split(r"\[\[(.*?)\]\]", t)))


def keep_names(line):
    """A line "head: name, name, ...": each name kept whole on one line (its spaces made non-breaking)."""
    head, _, names = line.partition(": ")
    return esc(head) + ": " + ", ".join(esc(n).replace(" ", "&nbsp;") for n in names.split(", ")) if names else esc(line)


def load_mk():
    sp = importlib.util.spec_from_file_location("make_record", Path(__file__).resolve().parent / "make_record.py")
    mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    return mk


def page(spec, fontdir, roll):
    css = CSS.replace("FONTDIR", fontdir)
    for k, v in (("ACCENT_TEXT", LOOK["accent_text"]), ("ACCENT", LOOK["accent"]), ("PAPER", LOOK["paper"]), ("INK2", LOOK["ink2"]), ("INK", LOOK["ink"]),
                 ("MUTED", LOOK["muted"]), ("HAIR", LOOK["hair"]), ("BAR_GREY", LOOK["bar_grey"]), ("HIGHLIGHT", LOOK["highlight"])):
        css = css.replace(k, v)
    css = (css.replace("HEADPX", f"{spec['head_px']}px").replace("NUMPX", str(spec["num_px"])).replace("ROWPX", str(spec["row_px"]))
           .replace("ROWPAD", str(spec["row_pad"])).replace("LABELPX", str(spec["label_px"])).replace("NOTEPX", str(spec["note_px"])).replace("COUNTPX", str(spec["count_px"])))
    h = "<br>".join(f'<span class="{"accent" if k == "accent" else "ink"}">{esc(t)}</span>' for t, k in spec["headline"])
    blocks = {}
    for i, r in enumerate(spec["rows"], 1):
        blocks[f"row{i}"] = (f'<div class="rows"><div class="row{" heavy" if r.get("heavy") else ""}"><div class="who">{esc(r["who"])}<span class="when">{esc(r["when"])}</span></div>'
                             f'<div class="said">{marked(r["text"])}</div></div></div>')
    b = spec["bars"]; top = max(x["value"] for x in b["items"])
    blocks["bars"] = (f'<div class="bars"><p class="bhead">{esc(b["head"])}</p>' + "".join(
        f'<div class="brow"><div class="blab"><span class="blabel">{esc(x["label"])}</span> <span class="bdoc">· {esc(x["doc"])}</span></div>'
        f'<span class="btrack"><span class="bar {"acc" if x.get("accent") else "grey"}" data-value="{x["value"]}" style="width:{100 * x["value"] / top:.4f}%"></span></span>'
        f'<div class="bval">{esc(x["text"])}</div></div>' for x in b["items"]) + "</div>")
    cls = {"Yea": "yea", "Nay": "nay", "Not Voting": "nv"}
    marks = "".join(f'<span class="m"><span class="mk {cls[r["vote_cast"]]}" data-vote="{esc(r["vote_cast"])}"></span><span class="key{"" if r["on_cjs_subcommittee"] == "yes" else " off"}"></span></span>' for r in roll)
    ro = spec["roll"]; L = ro["lines"]
    blocks["roll"] = (f'<div class="roll"><p class="rhead">{esc(ro["head"])}</p><div class="marks">{marks}</div>'
                      f'<div class="rlines"><span class="rl"><span class="sw yea" data-vote="Yea"></span>{esc(L[0])}</span><span class="rl"><span class="sw nay" data-vote="Nay"></span>{esc(L[1])}</span>'
                      f'<span class="rl"><span class="sw nv" data-vote="Not Voting"></span>{esc(L[2])}</span></div>'
                      f'<div class="rsub"><span class="swk"></span><span>{keep_names(L[3])}</span></div></div>')
    blocks["num"] = f'<div class="numrow"><div class="bar0"></div><div class="num">{esc(spec["number"])}</div><div class="numlabel">{esc(spec["number_label"])}</div></div>'
    blocks["note"] = f'<p class="note">{esc(spec["note"])}</p>'
    blocks["crops"] = "".join(f'<div class="crop"><img src="{esc(c["image"])}" alt=""><p class="cropcap">{esc(c["caption"])}</p></div>' for c in spec["crops"])
    body = "".join(blocks[k] for k in spec["order"])
    foots = "".join(f'<p class="foots">{esc(x)}</p>' for x in spec["foot_small"])
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(spec["kicker"])}</title><style>{css}</style>'
            f'<body><div class="card" id="card"><div class="kicker">{esc(spec["kicker"])}</div><h1>{h}</h1>{body}{foots}</div>' + MEASURE + "</body></html>")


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
        shutil.move(profile, profile + ".done")
    m = re.search(TITLE_RE, r.stdout)
    if not m:
        return None
    d = {k: int(m.group(i + 1)) for i, k in enumerate(["H", "BAD", "KL", "AH", "ALIKE", "SHAPES", "KEYOK"])}
    d["KINDS"] = m.group(8); d["NMARKS"] = int(m.group(9))
    d["FONTS"] = m.group(10)
    d["BARS"] = [x.split(",") for x in m.group(11).split("|") if x]
    d["MARKS"] = [x.split("~") for x in m.group(12).split("|") if x]
    return d


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    mk = load_mk()
    spec = mk.resolved_spec() if Path(argv[0]).resolve() == (mk.HERE / "build" / "spec.json").resolve() else json.loads(Path(argv[0]).read_text())
    roll = mk.the_24()
    out = Path(argv[1]).resolve(); htmlp = out.with_suffix(".html")
    htmlp.write_text(page(spec, spec.get("fonts_dir", "build/fonts"), roll), encoding="utf-8")
    d = measure(htmlp)
    if not d:
        print("could not measure the card", file=sys.stderr); return 1
    rec = out.parent / "record"
    with open(rec / "bars_drawn.tsv", "w", encoding="utf-8") as fh:
        fh.write("value\ttrack_left_px\tbar_middle_y_px\ttrack_width_px\tbar_width_px\n")
        for v, l, y, tw, bw in d["BARS"]:
            fh.write(f"{v}\t{float(l) * SCALE:.2f}\t{float(y) * SCALE:.2f}\t{float(tw) * SCALE:.2f}\t{float(bw) * SCALE:.2f}\n")
    with open(rec / "marks_drawn.tsv", "w", encoding="utf-8") as fh:
        fh.write("n\tvote_drawn\tshape\tfill\tborder\tkey_mark\tleft_px\ttop_px\n")
        for i, (v, shp, fill, border, key, l, t) in enumerate(d["MARKS"], 1):
            fh.write(f"{i}\t{v}\t{shp}\t{fill}\t{border}\t{'yes' if key == 'visible' else 'no'}\t{float(l) * SCALE:.2f}\t{float(t) * SCALE:.2f}\n")
    profile = tempfile.mkdtemp(prefix="hearing_card_chrome_", dir=os.environ.get("CARD_SCRATCH") or None)
    try:
        chrome([f"--screenshot={out.with_suffix('.png')}", f"--window-size={W},{d['H']}", f"--force-device-scale-factor={SCALE}", htmlp.as_uri()], profile)
    finally:
        shutil.move(profile, profile + ".done")
    if not out.with_suffix(".png").exists():
        print("no picture written", file=sys.stderr); return 1
    ratio = d["H"] / W
    ok_fonts = "newsreader" in d["FONTS"] and "inter" in d["FONTS"]
    print(f"{out.with_suffix('.png').name}: {int(W * SCALE)} x {round(d['H'] * SCALE)} px; height/width {ratio:.4f} (limit {MAX_RATIO}); boxes overflowing {d['BAD']}; "
          f"kicker lines {d['KL']}; title's accent at a line's head {'yes' if d['AH'] else 'no'}; marks: one size, each vote's marks alike {'yes' if d['ALIKE'] else 'no'}, {d['SHAPES']} shapes ({d['KINDS']}), key drawn as the marks {'yes' if d['KEYOK'] else 'no'} ({d['NMARKS']} marks); fonts loaded: {d['FONTS'] or 'NONE'}")
    return 0 if ratio <= MAX_RATIO and d["BAD"] == 0 and d["KL"] == 1 and d["AH"] == 1 and d["ALIKE"] == 1 and d["SHAPES"] == 3 and d["KEYOK"] == 1 and ok_fonts else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
