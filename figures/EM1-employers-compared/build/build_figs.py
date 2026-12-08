#!/usr/bin/env python3
"""Draws the employer-comparison figures as HTML pages (1500 by 1500 css px, the card style of the gifts repository's overview
figure), every number taken by script from data.json (written by figdata.py). Also writes elements.tsv: figure, element, text.
Arguments: 1 data.json; 2 the folder with the three Inter font files; 3 the output folder (must not exist).
Rendering to PNG is render.py's job."""
import base64
import html
import json
import sys
from pathlib import Path

DATA, FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
assert not OUT.exists(), OUT
OUT.mkdir(parents=True)
d = json.loads(DATA.read_text(encoding="utf-8"))
C = d["companies"]
SIX, FOUR = d["six"], d["four"]
ELEMENTS = []
INK, RED, DARK, GREY, RULE, BG, BLUE, MID = "#1b211e", "#c8321f", "#3b4340", "#5a625e", "#d8d2c4", "#f7f4ee", "#2a6aa8", "#6f7572"


def usd(x):
    return f"${x:,.0f}"


def mil(x):
    return f"${x / 1e6:.2f} million"


def n(x):
    return f"{x:,}"


def pct(a, b, places=1):
    return f"{a / b * 100:.{places}f}%"


def e(fig, el, text):
    """Registers a drawn text and returns it escaped."""
    ELEMENTS.append((fig, el, text))
    return html.escape(text, quote=False)


def faces():
    out = []
    for weight, name in ((400, "Inter-Regular.otf"), (700, "Inter-Bold.otf"), (800, "Inter-ExtraBold.otf")):
        data = base64.b64encode((FONTS / name).read_bytes()).decode("ascii")
        out.append(f'@font-face{{font-family:"Chart Inter";font-weight:{weight};src:url(data:font/otf;base64,{data}) format("opentype")}}')
    return "".join(out)


BASE = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{BG};color:{INK};font-family:"Chart Inter";font-variant-numeric:tabular-nums;overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:44px 56px 26px;display:flex;flex-direction:column}}
h1{{font-size:46px;line-height:1.1;font-weight:800;letter-spacing:-1.3px;text-wrap:balance}}
h1 em{{font-style:normal;color:{RED};display:block;margin-top:12px;text-wrap:balance}}
.sub{{font-size:24px;color:{GREY};font-weight:700;margin-top:16px;line-height:1.25;text-wrap:pretty}}
.chart{{flex:1;min-height:0;margin-top:20px;display:flex;flex-direction:column;position:relative}}
.legend{{display:flex;gap:40px;font-size:24px;font-weight:700;align-items:center;margin-bottom:22px}}
.legend span{{display:flex;align-items:center}}
.sw{{display:inline-block;width:44px;height:24px;border-radius:0 4px 4px 0;margin-right:12px}}
.cols,.row{{display:grid;column-gap:22px;align-items:center}}
.cols{{font-size:20px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase;align-items:end;line-height:1.2}}
.cols div{{padding-bottom:8px;border-bottom:5px solid {INK}}}
.cols .r{{text-align:right}}
.rows{{flex:1;min-height:0;display:grid;grid-auto-rows:1fr}}
.row{{border-bottom:2px solid {RULE};min-height:0;height:100%}}
.name{{font-weight:800;letter-spacing:-.6px;line-height:1.05}}
.plot{{position:relative;height:100%}}
.bar{{position:absolute;left:0;top:50%;border-radius:0 5px 5px 0;background:{DARK}}}
.bar.red{{background:{RED}}}
.val{{position:absolute;top:50%;transform:translateY(-50%);font-weight:800;white-space:nowrap;letter-spacing:-.5px}}
.val i{{font-style:normal;color:{GREY};font-weight:700}}
.num{{text-align:right;font-weight:800;letter-spacing:-.5px;white-space:nowrap}}
footer{{padding-top:14px;font-size:20.5px;line-height:1.28;color:{GREY}}}
footer .why{{color:{INK};font-weight:800;font-size:26px;margin-bottom:4px}}
footer div+div{{margin-top:3px}}
footer div{{text-wrap:pretty}}
svg text{{font-family:"Chart Inter"}}
"""
WHY = "A record of gifts shows who gave and who received, not why."
BASIS = ("Gifts by people who list each company as their employer in federal campaign filings, to the 533 members of Congress serving on "
         "Nov. 26, 2026; gifts dated Jan. 1, 2025 or later, in the federal filings the study read through Dec. 3, 2026; any amount counts; refunds are taken off. "
         "A gift to a member's campaign committee, joint fundraising committee or leadership PAC counts as a gift to the member. "
         "Every company is counted the same way (the study's matched filing count). The companies' PACs and lobbyists are not included.")
SRC = ("Sources: the study's public tables, github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts (federal campaign filings). "
       "Made by scripts and AI models; not checked by a person.")


def page(fig, h_black, h_red, sub, chart, css="", notes=(), basis=BASIS):
    foot = [f'<div class="why">{e(fig, "foot.why", WHY)}</div>', f'<div>{e(fig, "foot.basis", basis)}</div>']
    for i, t in enumerate(notes):
        foot.append(f'<div>{e(fig, f"foot.note{i + 1}", t)}</div>')
    foot.append(f'<div>{e(fig, "foot.sources", SRC)}</div>')
    subh = f'<div class="sub">{e(fig, "sub", sub)}</div>' if sub else ""
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(fig)}</title><style>{faces()}{BASE}{css}</style></head>'
           f'<body><div class="wrap"><h1>{e(fig, "h1.black", h_black)}<em>{e(fig, "h1.red", h_red)}</em></h1>{subh}'
           f'<div class="chart">{chart}</div><footer>{"".join(foot)}</footer></div></body></html>')
    (OUT / f"{fig}.html").write_text(doc, encoding="utf-8")


A = C["anthropic"]
four = d["four_total"]

# ---------------------------------------------------------------- EM1: the ranking of the 21 employers
fig = "EM1-employers-ranked"
order = sorted(C, key=lambda c: -C[c]["dollars"])
assert order[0] == "anthropic"
k, run = 0, 0.0
while k + 1 < len(order) and run + C[order[k + 1]]["dollars"] < A["dollars"]:
    k += 1
    run += C[order[k]]["dollars"]
names_k = [C[c]["name"] for c in order[1:k + 1]]
assert k >= 2
joined = ", ".join(names_k[:-1]) + " and " + names_k[-1]
top = A["dollars"]
rows = []
for i, c in enumerate(order, 1):
    x = C[c]
    w = x["dollars"] / top * 74
    cls = "bar red" if c == "anthropic" else "bar"
    rows.append(f'<div class="row"><div class="rk">{e(fig, f"row{i}.rank", str(i))}</div><div class="name">{e(fig, f"row{i}.name", x["name"])}</div>'
                f'<div class="plot"><div class="{cls}" style="width:{w:.3f}%"></div>'
                f'<div class="val" style="left:calc({w:.3f}% + 12px)">{e(fig, f"row{i}.usd", usd(x["dollars"]))}</div></div></div>')
css = (".cols,.row{grid-template-columns:34px 250px minmax(0,1fr)} .rk{font-size:20px;color:#5a625e;font-weight:700;text-align:right}"
       ".name{font-size:25px} .bar{height:26px;margin-top:-13px} .val{font-size:25px}")
page(fig,
     f"People who list Anthropic as their employer gave members of Congress {usd(A['dollars'])} since the start of 2025.",
     f"More than the employees of {joined} combined ({usd(run)}).",
     f"Gifts from each company's employees to the 533 members of Congress. The {len(order)} employers the study counts: Anthropic, Nvidia, "
     "11 other technology companies and 8 large companies outside technology.",
     f'<div class="rows">{"".join(rows)}</div>', css,
     notes=(f"Bar labels are rounded to the dollar. The study's main count for Anthropic, used in its other figures, gives {usd(d['anthropic_main_count']['dollars'])} "
            f"to {d['anthropic_main_count']['members']} members; this count reads the filings by the one method used for every company and gives "
            f"{usd(A['dollars'])} to {A['members']}.",))

# ---------------------------------------------------------------- EM2: givers and dollars per giver
fig = "EM2-givers"
gmax = max(C[c]["givers"] for c in SIX)
pmax = max(C[c]["per_giver"] for c in SIX)
rows = []
for c in SIX:
    x = C[c]
    wg, wp = x["givers"] / gmax * 62, x["per_giver"] / pmax * 62
    cls = "bar red" if c == "anthropic" else "bar"
    rows.append(f'<div class="row"><div class="name">{e(fig, f"{c}.name", x["name"])}</div>'
                f'<div class="plot"><div class="{cls}" style="width:{wg:.3f}%"></div><div class="val" style="left:calc({wg:.3f}% + 12px)">{e(fig, f"{c}.givers", n(x["givers"]))}</div></div>'
                f'<div class="plot"><div class="{cls}" style="width:{max(wp, 0.25):.3f}%"></div><div class="val" style="left:calc({max(wp, 0.25):.3f}% + 12px)">{e(fig, f"{c}.per_giver", usd(x["per_giver"]))}</div></div>'
                f'<div class="num">{e(fig, f"{c}.usd", usd(x["dollars"]))}</div></div>')
css = (".cols,.row{grid-template-columns:210px minmax(0,1fr) minmax(0,1fr) 190px} .name{font-size:34px} .bar{height:52px;margin-top:-26px}"
       ".val{font-size:34px} .num{font-size:30px}")
g, mz = C["google"], C["amazon"]
page(fig,
     f"{n(A['givers'])} givers account for all {usd(A['dollars'])} from Anthropic's employees: {usd(A['per_giver'])} each, on average.",
     f"Google's {n(g['givers'])} givers: {usd(g['per_giver'])} each. Amazon's {n(mz['givers'])}: {usd(mz['per_giver'])} each.",
     "People who gave to a member of Congress and listed the company as their employer, and what each gave on average.",
     f'<div class="cols"><div>{e(fig, "col1", "Employees of")}</div><div>{e(fig, "col2", "Givers")}</div><div>{e(fig, "col3", "Average per giver")}</div>'
     f'<div class="r">{e(fig, "col4", "All gifts")}</div></div><div class="rows">{"".join(rows)}</div>', css,
     notes=("A giver is a name as the study keys it (last name and first name, with spelling variants joined); two people with one name would count once. "
            "Averages and sums are rounded to the dollar.",))

# ---------------------------------------------------------------- EM3: gift size
fig = "EM3-gift-size"
rows = []
for c in SIX:
    x = C[c]
    big, allg = x["bins"][3]["gifts"], x["gifts"]
    assert sum(b["gifts"] for b in x["bins"]) == allg, c
    w = big / allg * 100
    rows.append(f'<div class="row"><div class="name">{e(fig, f"{c}.name", x["name"])}</div>'
                f'<div class="plot"><div class="track"></div><div class="bar red" style="width:{max(w, 0.3):.3f}%"></div>'
                f'<div class="val {"in" if w > 50 else ""}" style="left:{"18px" if w > 50 else f"calc({max(w, 0.3):.3f}% + 14px)"}">'
                f'{e(fig, f"{c}.share", pct(big, allg))} <i>{e(fig, f"{c}.count", f"{n(big)} of {n(allg)} gifts")}</i></div></div>'
                f'<div class="num">{e(fig, f"{c}.median", usd(x["median_gift"]))}</div></div>')
css = (f".cols,.row{{grid-template-columns:210px minmax(0,1fr) 190px}} .name{{font-size:34px}} .bar{{height:58px;margin-top:-29px;border-radius:0}}"
       f".track{{position:absolute;left:0;right:0;top:50%;height:58px;margin-top:-29px;background:#e4dfd3}} .val{{font-size:32px}} .val.in{{color:#fff}} .val.in i{{color:#fff}}"
       f".val i{{font-size:25px}} .num{{font-size:36px}}")
ms = C["microsoft"]
page(fig,
     f"{n(A['bins'][3]['gifts'])} of the {n(A['gifts'])} gifts from Anthropic's employees were $3,500 or more. $3,500 is the most a person may give a candidate per election.",
     f"From Google's employees: {n(g['bins'][3]['gifts'])} of {n(g['gifts'])}. Their median gift: {usd(g['median_gift'])}.",
     "Share of each company's employees' gifts to members of Congress that were $3,500 or more, and the median gift.",
     f'<div class="legend"><span><i class="sw" style="background:{RED};border-radius:0"></i>{e(fig, "legend1", "gifts of $3,500 or more")}</span>'
     f'<span><i class="sw" style="background:#e4dfd3;border-radius:0"></i>{e(fig, "legend2", "smaller gifts")}</span></div>'
     f'<div class="cols"><div>{e(fig, "col1", "Employees of")}</div><div>{e(fig, "col2", "Share of their gifts at $3,500 or more")}</div>'
     f'<div class="r">{e(fig, "col3", "Median gift")}</div></div><div class="rows">{"".join(rows)}</div>', css,
     notes=("The limit for 2025–2026, from one person to a candidate's committee, per election: Federal Election Commission. A gift to a joint "
            "fundraising committee counts once, at its full amount, and can be larger.",))

# ---------------------------------------------------------------- EM4: party
fig = "EM4-party"
rows = []
for c in SIX:
    x = C[c]
    t = x["dem_dollars"] + x["rep_dollars"] + x["ind_dollars"]
    assert abs(t - x["dollars"]) < 0.02, c
    wd, wi, wr = x["dem_dollars"] / t * 100, x["ind_dollars"] / t * 100, x["rep_dollars"] / t * 100
    rows.append(f'<div class="row"><div class="name">{e(fig, f"{c}.name", x["name"])}</div>'
                f'<div class="plot"><div class="stack"><div class="seg" style="left:0;width:{wd:.3f}%;background:{BLUE}"></div>'
                f'<div class="seg" style="left:{wd:.3f}%;width:{wi:.3f}%;background:{MID}"></div>'
                f'<div class="seg" style="left:{wd + wi:.3f}%;width:{wr:.3f}%;background:{RED}"></div>'
                f'<div class="val in" style="left:16px">{e(fig, f"{c}.dem", pct(x["dem_dollars"], t))}</div>'
                + (f'<div class="val in" style="right:16px">{e(fig, f"{c}.rep", pct(x["rep_dollars"], t))}</div></div>' if wr > 9 else
                   f'</div><div class="val" style="left:calc(88% + 12px)">{e(fig, f"{c}.rep", pct(x["rep_dollars"], t))}</div>')
                + f'</div><div class="num">{e(fig, f"{c}.rep_usd", usd(x["rep_dollars"]))}</div></div>')
css = (f".cols,.row{{grid-template-columns:210px minmax(0,1fr) 230px}} .name{{font-size:34px}} .stack{{position:absolute;left:0;top:0;bottom:0;width:88%}} .seg{{position:absolute;top:50%;height:58px;margin-top:-29px}}"
       f".val{{font-size:32px}} .val.in{{color:#fff}} .val.out{{color:#fff}} .num{{font-size:34px}}")
page(fig,
     f"Anthropic's employees split it down the middle: {mil(A['dem_dollars'])} to Democrats in Congress, {mil(A['rep_dollars'])} to Republicans.",
     f"The employees of Google, Microsoft, Amazon and Meta together gave Republican members {mil(four['rep_dollars'])}.",
     "Where each company's employees' dollars went, by the party of the member who received them.",
     f'<div class="legend"><span><i class="sw" style="background:{BLUE};border-radius:0"></i>{e(fig, "legend1", "to Democrats")}</span>'
     f'<span><i class="sw" style="background:{MID};border-radius:0"></i>{e(fig, "legend2", "to independents")}</span>'
     f'<span><i class="sw" style="background:{RED};border-radius:0"></i>{e(fig, "legend3", "to Republicans")}</span></div>'
     f'<div class="cols"><div>{e(fig, "col1", "Employees of")}</div><div>{e(fig, "col2", "Share of their dollars, by party")}</div>'
     f'<div class="r">{e(fig, "col3", "To Republicans")}</div></div><div class="rows">{"".join(rows)}</div>', css,
     notes=(f"Exact: Anthropic's employees gave Democrats {usd(A['dem_dollars'])}, Republicans {usd(A['rep_dollars'])} and independents {usd(A['ind_dollars'])}. "
            f"The four companies' employees gave Democrats {usd(four['dem_dollars'])} and Republicans {usd(four['rep_dollars'])}. Party as the study lists each member.",))

# ---------------------------------------------------------------- EM5: month by month
fig = "EM5-months"
months = [f"{y}-{m:02d}" for y in (2025, 2026) for m in range(1, 13)][:23]
am = [A["months"].get(m, 0.0) for m in months]
fm = [sum(C[c]["months"].get(m, 0.0) for c in FOUR) for m in months]
assert abs(sum(am) - A["dollars"]) < 0.02 and abs(sum(fm) - four["dollars"]) < 0.05
peak = max(range(len(months)), key=lambda i: am[i])
MON = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
peak_name = f"{['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(months[peak][5:]) - 1]} {months[peak][:4]}"
W, H, L, R_, T_, B_ = 1388, 850, 96, 10, 34, 74
ymax = 2500000
pw, ph = W - L - R_, H - T_ - B_
slot = pw / len(months)
bw = slot * 0.36
sv = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
for v in range(0, ymax + 1, 500000):
    y = T_ + ph - v / ymax * ph
    sv.append(f'<line x1="{L}" x2="{W - R_}" y1="{y:.1f}" y2="{y:.1f}" stroke="{RULE}" stroke-width="{3 if v == 0 else 2}"/>')
    lab = "$0" if v == 0 else (f"${v / 1e6:.1f}M" if v % 1000000 else f"${v // 1000000}M")
    sv.append(f'<text x="{L - 12}" y="{y + 8:.1f}" text-anchor="end" font-size="22" font-weight="700" fill="{GREY}">{e(fig, f"y.{v}", lab)}</text>')
for i, m in enumerate(months):
    x0 = L + i * slot + slot / 2
    ha, hf = am[i] / ymax * ph, fm[i] / ymax * ph
    sv.append(f'<rect x="{x0 - bw - 1:.1f}" y="{T_ + ph - ha:.1f}" width="{bw:.1f}" height="{max(ha, 0):.1f}" fill="{RED}"/>')
    sv.append(f'<rect x="{x0 + 1:.1f}" y="{T_ + ph - hf:.1f}" width="{bw:.1f}" height="{max(hf, 0):.1f}" fill="{DARK}"/>')
    mi = int(m[5:]) - 1
    if mi % 3 == 0:
        sv.append(f'<text x="{x0:.1f}" y="{T_ + ph + 30}" text-anchor="middle" font-size="22" font-weight="700" fill="{GREY}">{e(fig, f"x.{m}", MON[mi])}</text>')
    if mi == 0:
        sv.append(f'<text x="{x0 - slot / 2 + 4:.1f}" y="{T_ + ph + 62}" text-anchor="start" font-size="24" font-weight="800" fill="{INK}">{e(fig, f"x.year.{m[:4]}", m[:4])}</text>')
xp = L + peak * slot + slot / 2
sv.append(f'<text x="{xp - bw - 16:.1f}" y="{T_ + ph - am[peak] / ymax * ph + 30:.1f}" text-anchor="end" font-size="30" font-weight="800" fill="{INK}">{e(fig, "peak.label", f"{MON[int(months[peak][5:]) - 1]} {months[peak][:4]}: {usd(am[peak])}")}</text>')
sv.append(f'<text x="{xp - bw - 16:.1f}" y="{T_ + ph - am[peak] / ymax * ph + 62:.1f}" text-anchor="end" font-size="24" font-weight="700" fill="{GREY}">{e(fig, "peak.sub", "from Anthropic's employees, in one month")}</text>')
sv.append("</svg>")
in26 = A["dollars_2026"]
page(fig,
     f"In {peak_name} alone, Anthropic's employees gave members of Congress {usd(am[peak])}.",
     f"More than Google's employees gave in all 23 months since the start of 2025: {usd(g['dollars'])}.",
     f"Gifts by month. {pct(in26, A['dollars'], 0)} of the {usd(A['dollars'])} from Anthropic's employees is dated 2026.",
     f'<div class="legend"><span><i class="sw" style="background:{RED};border-radius:0"></i>{e(fig, "legend1", "Anthropic's employees")}</span>'
     f'<span><i class="sw" style="background:{DARK};border-radius:0"></i>{e(fig, "legend2", "employees of Google, Microsoft, Amazon and Meta, together")}</span></div>'
     + "".join(sv), "",
     notes=(f"Each gift in the month of its date. The last month is not whole: the latest gift counted is dated {MON[int(d['last_line_date'][5:7]) - 1]} {int(d['last_line_date'][8:])}, {d['last_line_date'][:4]}.",))

# ---------------------------------------------------------------- EM6: members at each level
fig = "EM6-members-by-level"
LEV = [("members", "Any gift"), ("members_10k", "$10,000 or more"), ("members_50k", "$50,000 or more"), ("members_100k", "$100,000 or more")]
mx = max(C[c]["members"] for c in SIX)
rows = []
for c in SIX:
    x = C[c]
    cells = []
    for key, _ in LEV:
        w = x[key] / mx * 66
        cls = "bar red" if c == "anthropic" else "bar"
        cells.append(f'<div class="plot"><div class="{cls}" style="width:{w:.3f}%"></div><div class="val" style="left:calc({w:.3f}% + {10 if x[key] else 0}px)">{e(fig, f"{c}.{key}", n(x[key]))}</div></div>')
    rows.append(f'<div class="row"><div class="name">{e(fig, f"{c}.name", x["name"])}</div>{"".join(cells)}</div>')
css = (".cols,.row{grid-template-columns:200px repeat(4,minmax(0,1fr))} .name{font-size:34px} .bar{height:52px;margin-top:-26px} .val{font-size:34px}")
others50 = [C[c]["members_50k"] for c in SIX if c != "anthropic"]
page(fig,
     f"{n(A['members_10k'])} members of Congress received $10,000 or more from Anthropic's employees. From Google's: {n(g['members_10k'])}.",
     f"{n(A['members_50k'])} received $50,000 or more. From the other five companies' employees: {', '.join(str(v) for v in others50[:-1])} and {others50[-1]}.",
     "How many of the 533 members received gifts from each company's employees, by the size of the member's total.",
     f'<div class="cols"><div>{e(fig, "col0", "Employees of")}</div>' + "".join(f'<div>{e(fig, f"col.{key}", lab)}</div>' for key, lab in LEV)
     + f'</div><div class="rows">{"".join(rows)}</div>', css,
     notes=("A member's total is the sum of the gifts from that company's employees since Jan. 1, 2025.",))

# ---------------------------------------------------------------- EM7: the five largest recipients of each
fig = "EM7-top-five"
PCOL = {"D": BLUE, "R": RED, "I": MID}
panels = []
rcount = {}
for c in SIX:
    x = C[c]
    rcount[c] = sum(1 for t in x["top"][:5] if t["party"] == "R")
    lis = []
    for i, t in enumerate(x["top"][:5], 1):
        lis.append(f'<div class="li"><span class="tag" style="background:{PCOL[t["party"]]}">{e(fig, f"{c}.{i}.party", t["party"])}</span>'
                   f'<span class="who">{e(fig, f"{c}.{i}.name", t["name"])} <i>{e(fig, f"{c}.{i}.state", t["party"] + "-" + t["state"])}</i></span>'
                   f'<span class="amt">{e(fig, f"{c}.{i}.usd", usd(t["dollars"]))}</span></div>')
    head = x["name"] + "'s employees"
    panels.append(f'<div class="panel{" hot" if c == "anthropic" else ""}"><div class="ph">{e(fig, f"{c}.head", head)}</div>{"".join(lis)}</div>')
others_r = sum(v for c, v in rcount.items() if c != "anthropic")
css = (f".grid{{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,1fr);gap:18px 40px}}"
       f".panel{{display:flex;flex-direction:column;border-top:5px solid {INK};padding-top:8px}} .panel.hot{{border-top-color:{RED}}}"
       f".ph{{font-size:25px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;margin-bottom:4px}} .panel.hot .ph{{color:{RED}}}"
       f".li{{flex:1;display:flex;align-items:center;border-bottom:2px solid {RULE};font-size:27px;font-weight:800;letter-spacing:-.5px;white-space:nowrap}}"
       f".tag{{display:inline-block;width:34px;height:34px;line-height:34px;text-align:center;color:#fff;font-size:21px;margin-right:12px;border-radius:4px;flex:none}}"
       f".who{{flex:1;overflow:hidden;text-overflow:clip}} .who i{{font-style:normal;color:{GREY};font-weight:700;font-size:23px}} .amt{{flex:none;margin-left:10px}}")
WORD = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
page(fig,
     f"{WORD[rcount['anthropic']].capitalize()} of the five members of Congress who received the most from Anthropic's employees are Republicans.",
     f"On the other five companies' lists, {WORD.get(others_r, str(others_r))} of the 25 places is a Republican's.",
     "The five members who received the most from each company's employees since Jan. 1, 2025.",
     f'<div class="grid">{"".join(panels)}</div>', css,
     notes=("Amounts are rounded to the dollar. D Democrat, R Republican, I independent, as the study lists each member.",))

# ---------------------------------------------------------------- EM8: committees
fig = "EM8-committees"
cm = d["committees"]
ahead = sum(1 for r in cm if r["anthropic"] > r["four"])
show = sorted(cm, key=lambda r: -r["anthropic"])[:12]
cmax = max(max(r["anthropic"], r["four"]) for r in show)


def cname(r):
    s = r["name"].replace("Committee on the ", "").replace("Select Committee on ", "").replace("Committee on ", "")
    s = s.replace("Banking, Housing, and Urban Affairs", "Banking").replace("Commerce, Science, and Transportation", "Commerce")
    s = s.replace("Health, Education, Labor, and Pensions", "Health, Education, Labor").replace("Environment and Public Works", "Environment")
    s = s.replace("Rules and Administration", "Rules").replace("Small Business and Entrepreneurship", "Small Business")
    return f"{r['chamber']} {s}"


rows = []
for i, r in enumerate(show, 1):
    wa, wf = r["anthropic"] / cmax * 70, r["four"] / cmax * 70
    rows.append(f'<div class="row"><div class="name">{e(fig, f"row{i}.name", cname(r))}</div><div class="plot">'
                f'<div class="bar red" style="width:{wa:.3f}%;margin-top:-25px"></div><div class="val" style="left:calc({wa:.3f}% + 10px);margin-top:-13px">{e(fig, f"row{i}.anthropic", usd(r["anthropic"]))}</div>'
                f'<div class="bar" style="width:{wf:.3f}%;margin-top:2px"></div><div class="val g" style="left:calc({wf:.3f}% + 10px);margin-top:14px">{e(fig, f"row{i}.four", usd(r["four"]))}</div>'
                f'</div></div>')
css = (f".cols,.row{{grid-template-columns:380px minmax(0,1fr)}} .name{{font-size:27px}} .bar{{height:23px}} .val{{font-size:23px}} .val.g{{color:{GREY}}}")
first = show[0]
page(fig,
     f"On {ahead} of the {len(cm)} full committees of Congress, the members received more from Anthropic's employees than from the employees of Google, Microsoft, Amazon and Meta combined.",
     f"{cname(first)}: {usd(first['anthropic'])} against {usd(first['four'])}.",
     "The 12 committees whose members received the most from Anthropic's employees.",
     f'<div class="legend"><span><i class="sw" style="background:{RED}"></i>{e(fig, "legend1", "from Anthropic's employees")}</span>'
     f'<span><i class="sw" style="background:{DARK}"></i>{e(fig, "legend2", "from the employees of Google, Microsoft, Amazon and Meta, together")}</span></div>'
     f'<div class="cols"><div>{e(fig, "col1", "Committee")}</div><div>{e(fig, "col2", "Gifts their members received")}</div></div>'
     f'<div class="rows">{"".join(rows)}</div>', css,
     notes=("Members as each chamber's page listed them on Dec. 7, 2026. A member who sits on several committees is counted on each, so the committees' "
            "dollars cannot be added. Counted on the matched filing count for every company; the all-committees figure of this repository uses the study's "
            f"main count for Anthropic, which gives {usd(first['anthropic_in_MA1_main_count'])} for {cname(first)}.",))

# ---------------------------------------------------------------- EM9: the givers of Anthropic's money
fig = "EM9-anthropic-givers"
gt = A["giver_totals"]
assert len(gt) == A["givers"] and abs(sum(gt) - A["dollars"]) < 0.02
n50 = sum(1 for v in gt if v >= 50000)
assert n50 == A["givers_50k"]
W, H, L, R_, T_, B_ = 1388, 730, 110, 10, 20, 56
ymax = 800000
pw, ph = W - L - R_, H - T_ - B_
slot = pw / len(gt)
sv = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
for v in range(0, ymax + 1, 200000):
    y = T_ + ph - v / ymax * ph
    sv.append(f'<line x1="{L}" x2="{W - R_}" y1="{y:.1f}" y2="{y:.1f}" stroke="{RULE}" stroke-width="{3 if v == 0 else 2}"/>')
    sv.append(f'<text x="{L - 12}" y="{y + 8:.1f}" text-anchor="end" font-size="22" font-weight="700" fill="{GREY}">{e(fig, f"y.{v}", "$0" if v == 0 else f"${v // 1000}K")}</text>')
for i, v in enumerate(gt):
    hh = v / ymax * ph
    sv.append(f'<rect x="{L + i * slot + 1:.1f}" y="{T_ + ph - hh:.1f}" width="{slot - 2:.1f}" height="{max(hh, 1):.1f}" fill="{RED if v >= 50000 else DARK}"/>')
xb = L + n50 * slot
sv.append(f'<line x1="{xb:.1f}" x2="{xb:.1f}" y1="{T_ + 60}" y2="{T_ + ph + 8}" stroke="{INK}" stroke-width="3" stroke-dasharray="8 6"/>')
sv.append(f'<text x="{xb + 14:.1f}" y="{T_ + 84}" font-size="26" font-weight="800" fill="{INK}">{e(fig, "split.right", f"the other {len(gt) - n50} givers: {usd(sum(v for v in gt if v < 50000))}")}</text>')
sv.append(f'<text x="{L + slot * 2.5:.1f}" y="{T_ + 30}" font-size="30" font-weight="800" fill="{INK}">{e(fig, "largest", f"the largest: {usd(gt[0])}, to {A['largest_giver_members']} members of Congress")}</text>')
sv.append(f'<text x="{L + 4:.1f}" y="{H - 14}" font-size="24" font-weight="800" fill="{RED}">{e(fig, "split.left", f"{n50} givers of $50,000 or more: {usd(A['givers_50k_dollars'])}")}</text>')
sv.append(f'<text x="{W - R_}" y="{H - 14}" text-anchor="end" font-size="22" font-weight="700" fill="{GREY}">{e(fig, "x.note", f"each bar is one giver; {len(gt)} givers, largest first")}</text>')
sv.append("</svg>")
cmp_rows = "".join(f'<div class="cell{" hot" if c == "anthropic" else ""}"><b>{e(fig, f"cmp.{c}.n", n(C[c]["givers_50k"]))}</b><span>{e(fig, f"cmp.{c}.name", C[c]["name"])}</span></div>' for c in SIX)
css = (f".cmp{{margin-top:10px;border-top:5px solid {INK};padding-top:10px}} .cmph{{font-size:20px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase}}"
       f".cells{{display:grid;grid-template-columns:repeat(6,1fr);margin-top:6px}} .cell b{{display:block;font-size:54px;font-weight:800;letter-spacing:-1.5px;line-height:1}}"
       f".cell span{{font-size:25px;font-weight:700;color:{GREY}}} .cell.hot b{{color:{RED}}} .cell.hot span{{color:{INK}}}")
page(fig,
     f"{n50} givers account for {usd(A['givers_50k_dollars'])} of the {usd(A['dollars'])} from Anthropic's employees. Each gave $50,000 or more.",
     f"The ten largest gave {usd(A['top10_givers_dollars'])}.",
     "What each of the people who list Anthropic as their employer gave to members of Congress since Jan. 1, 2025.",
     "".join(sv) + f'<div class="cmp"><div class="cmph">{e(fig, "cmp.head", "Givers of $50,000 or more to members of Congress, among each company's employees")}</div><div class="cells">{cmp_rows}</div></div>', css,
     notes=("A giver is a name as the study keys it (last name and first name, with spelling variants joined); two people with one name would count once. "
            "No giver is named on this figure; the filings name them.",))

with (OUT / "elements.tsv").open("w", encoding="utf-8", newline="") as fh:
    fh.write("figure\telement\ttext\n")
    for fg, el, tx in ELEMENTS:
        assert "\t" not in tx and "\n" not in tx
        fh.write(f"{fg}\t{el}\t{tx}\n")
print("figures", sorted(p.name for p in OUT.glob("*.html")), "| elements", len(ELEMENTS))
for fg, el, tx in ELEMENTS:
    if el in ("h1.black", "h1.red"):
        print(f"  {fg} {el}: {tx}")
