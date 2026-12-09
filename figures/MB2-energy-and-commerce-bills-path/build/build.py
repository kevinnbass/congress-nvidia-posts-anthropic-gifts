"""The path of the four bills: writes the picture's page (HTML, 1500 by 1500, drawn at 2x) from elements.tsv and record/: one row a
bill, in the order the bills were introduced, and, with --render, opens it in Chrome through Playwright for Python and saves figure.png
at 3000 by 3000 pixels. With --measure it prints every drawn string's place and size, and each block's box and lines, as JSON.

Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>]
Without --measure or --render it writes figure.html only. The page carries its fonts (build/fonts); it reads no font of the system.
A bill number, a dollar amount, a date, a vote, a quarter span and "X of Y" are drawn with no-break spaces (KEEP); --measure reports any of
them that the page breaks across two lines ("breaks"). --plant break forces a line break inside one date, the control of that test.
"""
import argparse
import json
import os
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE.parent
PAPER, INK, RED, GREY, RULE, AMBER, AMBER_EDGE, OPEN = '#f7f4ee', '#1b211e', '#c8321f', '#5a625e', '#d8d2c4', '#f3e3bf', '#c98a12', '#ffffff'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'
STATIONS = ['INREF', 'SUB', 'COM', 'REP', 'PASS', 'SEN', 'SFL']
TILE, QW, CW, DOT = 248, 160, 250, 40  # px on the 1500 page: the tile column, the quarter cells, the clients' count, a station's dot
BILLS = ['5360', '7757', '9340', '9925']  # the order the bills were introduced
KEEP = [r'H\.R\.\s\d+', r'\$[\d,]+', r'No\.\s\d+', r'\d+\s-\s\d+', r'\d+\sof\s(?:its\s|the\s)?\d+',
        r'(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)\s\d{1,2}(?:,\s\d{4})?',
        r'(?:\d{4}\s)?Q\d(?:\s\d{4})?\sto\s(?:\d{4}\s)?Q\d(?:\s\d{4})?', r'Q\d\s\d{4}']
NAMES = {'1': ['7757'], '2': ['7757'], '3': ['5360', '9340', '9925']}  # which bill each quarter's report lists by number


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


def keep(text):
    """The text (HTML-escaped) with every KEEP span set in a span that does not wrap, its spaces made no-break spaces."""
    spans = sorted({(m.start(), m.end()) for k in KEEP for m in re.finditer(k, text)})
    out, at = [], 0
    for a, b in spans:
        if a < at:  # inside a span already kept
            continue
        out += [text[at:a], '<span class="nb">', text[a:b].replace(' ', '\u00a0'), '</span>']
        at = b
    return ''.join(out) + text[at:]


def page(plant=None):
    """plant: None; 'tall' (the page planted 60 px taller) or 'h1' (a fourth headline line), controls of the page's limits; 'break' (a
    line break forced inside the date of H.R. 7757's row line), the control of the no-break test."""
    E = {e['element_id']: e for e in tsv(ENTRY / 'elements.tsv')}
    if plant == 'h1':
        E['h1'] = dict(E['h1'], text=E['h1']['text'] + ' ' + E['h1']['text'][:60])
    bills = {b['bill'].split()[1]: b for b in tsv(ENTRY / 'record' / 'bills.tsv')}
    spons = {s['bill'].split()[1]: s for s in tsv(ENTRY / 'record' / 'sponsors.tsv')}
    full = ['INTRODUCED', 'REFERRED', 'SUBCOMMITTEE MARK-UP', 'COMMITTEE MARK-UP', 'REPORTED', 'PASSED THE HOUSE', 'RECEIVED IN THE SENATE', 'SENATE FLOOR']
    idx = lambda s: max(0, full.index(s) - 1)  # noqa: E731  introduced and referred share the first column
    reached = {}
    for n, b in bills.items():
        got = {x.rsplit(' ', 1)[0] for x in b['stations_reached'].split('; ')}
        reached[n] = dict(got={idx(s) for s in full if s in got}, furthest=idx(b['furthest_station']))

    def t(k, cls=''):
        e = E[k]
        w = {'bold': 700, 'regular': 400}[e['weight']]
        txt, extra = keep(escape(e['text'])), ''
        if plant == 'break' and k == 'st7757':  # no span kept, and the line as narrow as its longest word
            txt, extra = escape(e['text']), ';width:min-content'
        return f'<div class="t {cls}" data-el="{k}" style="font-size:{e["size_px_on_1500"]}px;font-weight:{w}{extra}">{txt}</div>'

    top = (f'<div class="blk" data-blk="headline">{t("h1", "h1")}</div>'
           f'<div class="blk subs" data-blk="sub-head">{t("sub.m", "sub")}{t("sub.b", "sub")}</div>'
           f'<div class="blk key" data-blk="key"><span class="sw tile gift"></span>{t("key.tile", "lk")}'
           f'<span class="dot fur lg"></span>{t("key.red", "lk")}</div>')
    heads = (f'<div class="blk heads" data-blk="panel heads"><div class="hrow"><div class="hcell">{t("hd.tile", "ch")}</div>'
             f'<div class="right"><div class="l1">{t("hd.q", "ch qh")}'
             f'<div class="qwrap"><div class="qcells">' + ''.join(f'<div class="qc">{t("hd.q" + q, "ch qn")}</div>' for q in '123') +
             f'</div></div>{t("hd.count", "ch cnth")}</div>'
             '<div class="track sth">' + ''.join(f'<div class="sc">{t("hd." + k, "ch st")}</div>' for k in STATIONS) + '</div></div></div></div>')
    rows = []
    for n in BILLS:
        s = spons[n]
        zero = float(s['anthropic_employee_all']) == 0
        tile = (f'<div class="tile {"zero" if zero else "gift"}">' + t(f't{n}.name', 'tn') + t(f't{n}.usd', 'tu' + (' z' if zero else '')) +
                t(f't{n}.place', 'tp') + '</div>')
        cells = ''.join(f'<div class="qc {"on" if n in NAMES[q] else ""}"></div>' for q in '123')
        cnt = t(f'cnt{n}.n', 'cn' + ('' if f'cnt{n}.l' in E else ' ph')) + (t(f'cnt{n}.l', 'cl') if f'cnt{n}.l' in E else '')
        l1 = f'<div class="l1">{t(f"r{n}.num", "num")}<div class="qwrap"><div class="qcells">{cells}</div></div><div class="cnt">{cnt}</div></div>'
        r = reached[n]
        st = []
        for i, k in enumerate(STATIONS):
            on, fur = i in r['got'], i == r['furthest']
            inner = f'<div class="dot {"on" if on else ""} {"fur" if fur else ""}"></div>'
            if i == 0 and f's{n}.IN' in E:
                inner += t(f's{n}.IN', 'sd')
            if fur:
                inner += t(f's{n}.FUR', 'sd red')
            st.append(f'<div class="sc">{inner}</div>')
        left = (r['furthest'] + 0.5) / len(STATIONS) * 100
        track = (f'<div class="track"><div class="rail"></div><div class="rail done" style="left:{50 / len(STATIONS):.4f}%;width:{left - 50 / len(STATIONS):.4f}%"></div>'
                 + ''.join(st) + '</div>')
        rows.append(f'<div class="row" data-bill="{n}"><div class="top"><div class="tcol">{tile}</div><div class="right">{l1}{track}</div></div>'
                    f'{t(f"st{n}", "status")}</div>')
    marks = f'<div class="blk marks" data-blk="marks">{"".join(rows)}</div>'
    feet = (f'<div class="blk feet" data-blk="feet"><div class="fl">{t("c1", "c")}{t("c2", "c")}</div><div class="fl">{t("f.roster", "f")}</div>'
            f'<div class="fl">{t("f.notice", "f")}</div><div class="fl">{t("f.src", "f")}</div></div>')
    H = 1500 + (60 if plant == 'tall' else 0)
    css = f"""{fonts()}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1500px;height:{H}px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{position:relative;width:1500px;height:{H}px;padding:22px 50px 14px;overflow:hidden;display:flex;flex-direction:column}}
.t{{line-height:1.16}} .nb{{white-space:nowrap}}
.h1{{line-height:1.06;letter-spacing:-.01em}} [data-blk=headline]{{padding-bottom:4px}}
.subs{{border-top:3px solid {INK};margin-top:10px;padding-top:7px;line-height:1.16}} .subs .t{{display:inline;margin-right:.3em;line-height:1.16}}
.key{{display:flex;align-items:center;gap:10px;margin-top:5px;white-space:nowrap}} .lk{{color:{GREY};margin-right:18px}}
.sw{{display:inline-block;width:40px;height:24px;border-radius:4px;flex:0 0 40px}}
.heads{{margin-top:5px;border-top:3px solid {INK};padding-top:6px}}
.hrow,.top{{display:grid;grid-template-columns:{TILE}px minmax(0,1fr);column-gap:18px}}
.hcell{{align-self:end}}
.ch{{color:{GREY};letter-spacing:.02em;line-height:1.08}}
.l1{{display:grid;grid-template-columns:minmax(0,1fr) {QW}px {CW}px;column-gap:14px;align-items:end}}
.qwrap{{display:flex;flex-direction:column;align-items:center}} .qh{{text-align:right}}
.qcells{{display:flex;gap:8px}} .qc{{width:42px;height:34px;border:3px solid {INK};display:flex;align-items:center;justify-content:center}}
.heads .qc{{border:0;height:auto}} .qc.on{{background:{INK}}}
.cnth{{text-align:right}}
.track{{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));position:relative}}
.sth{{margin-top:6px;align-items:end}} .st{{text-align:center}}
.marks{{flex:1;display:flex;flex-direction:column;justify-content:space-evenly}}
.row{{border-top:1px solid {RULE};padding:8px 0 6px}}
.l1{{padding-bottom:3px}} .l1 .num{{line-height:1.1}} .l1 .cnt{{text-align:right}} .cn{{line-height:1.1}} .cn.ph{{color:{GREY};font-weight:400}} .cl{{color:{GREY}}}
.tile{{border-radius:8px;padding:8px 6px}} .tn{{white-space:nowrap}} .tile.gift,.sw.gift{{background:{AMBER};border:2px solid {AMBER_EDGE}}}
.tile.zero{{background:{OPEN};border:2px dashed #9a9a9a}} .tu{{line-height:1.12}} .tu.z{{color:#7a7a7a}} .tp{{color:{GREY}}}
.rail{{position:absolute;left:{50 / 7:.4f}%;right:{50 / 7:.4f}%;top:{DOT // 2 + 10 - 2}px;height:4px;background:{RULE}}}
.rail.done{{right:auto;height:8px;top:{DOT // 2 + 10 - 4}px;background:{INK}}}
.sc{{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center}}
.dot{{width:{DOT}px;height:{DOT}px;border-radius:50%;border:4px solid {INK};background:{PAPER};margin:10px 0 4px;position:relative;z-index:1}}
.dot.on{{background:{INK}}} .dot.fur{{background:{RED};border-color:{RED}}}
.dot.lg{{display:inline-block;margin:0;width:26px;height:26px;flex:0 0 26px}}
.sd{{line-height:1.08;white-space:nowrap}} .sc:last-child .sd{{align-self:flex-end}} .sd.red{{color:{RED}}}
.status{{margin-top:6px;line-height:1.16}}
.feet{{margin-top:6px;border-top:3px solid {INK};padding-top:5px}} .fl .t{{display:inline;margin-right:.4em;line-height:1.17}} .fl{{line-height:1.17}} .f{{color:{GREY}}}
"""
    body = f'<div class="wrap">{top}{heads}{marks}{feet}</div>'
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


def launch(pw, chrome, home):
    """Chrome with its own home folder (so it reads and writes nothing of the user's) and without its crash reporter."""
    home = Path(home)
    home.mkdir(parents=True, exist_ok=True)
    kw = {'headless': True, 'args': ['--headless=new', '--disable-crash-reporter'],
          'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if chrome:
        kw['executable_path'] = chrome
    return pw.chromium.launch(**kw)


MEASURE = """(keep) => {
  const out = [], breaks = [];
  for (const e of document.querySelectorAll('[data-el]')) {
    const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    const rg = document.createRange(); rg.selectNodeContents(e);
    const lines = [...rg.getClientRects()].map(x => [x.left, x.top, x.width, x.height]);
    const p = e.parentElement.getBoundingClientRect();
    out.push({el: e.dataset.el, x: r.left, y: r.top, w: r.width, h: r.height, font: parseFloat(cs.fontSize), lines: lines.length,
              text_w: Math.max(0, ...lines.map(l => l[2])), text_right: Math.max(0, ...lines.map(l => l[0] + l[2])),
              over_right: e.scrollWidth > e.clientWidth + 1, parent: [p.left, p.top, p.width, p.height]});
    const tx = e.textContent, nodes = [], walker = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    let nd, at = 0;
    while ((nd = walker.nextNode())) { nodes.push([nd, at]); at += nd.nodeValue.length; }
    const pos = i => { let k = 0; while (k + 1 < nodes.length && nodes[k + 1][1] <= i) k++; return [nodes[k][0], i - nodes[k][1]]; };
    for (const k of keep) for (const m of tx.matchAll(new RegExp(k, 'g'))) {
      const r2 = document.createRange(); r2.setStart(...pos(m.index)); const [en, eo] = pos(m.index + m[0].length - 1); r2.setEnd(en, eo + 1);
      const mids = new Set([...r2.getClientRects()].filter(x => x.width > 0.5).map(x => Math.floor((x.top + x.height / 2) / 6 + 0.5)));
      if (mids.size > 1) breaks.push([e.dataset.el, m[0]]);
    }
  }
  const blocks = [];
  for (const b of document.querySelectorAll('[data-blk]')) {
    const r = b.getBoundingClientRect();
    const tops = new Set();
    for (const e of b.querySelectorAll('[data-el]')) {
      const rg = document.createRange(); rg.selectNodeContents(e);
      for (const x of rg.getClientRects()) tops.add(Math.floor((x.top + x.height / 2) / 6 + 0.5));
    }
    blocks.push({blk: b.dataset.blk, top: r.top, height: r.height, bottom: r.bottom, lines: tops.size});
  }
  const w = document.querySelector('.wrap');
  const cells = [...document.querySelectorAll('[data-blk], .row, .l1, .tile')].map(c => ({cls: c.className, over: c.scrollHeight > c.clientHeight + 1 || c.getBoundingClientRect().right > 1450.5, sh: c.scrollHeight, ch: c.clientHeight}));
  return {elements: out, breaks, blocks, page_over: w.scrollHeight > w.clientHeight + 1, page_sh: w.scrollHeight, page_w: w.clientWidth, page_h: w.clientHeight, cells};
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plant', choices=('tall', 'h1', 'break'), help='controls of the page limits and of the no-break test')
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    doc = page(plant=a.plant)
    (out / 'figure.html').write_text(doc)
    if not (a.measure or a.render):
        return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(NO_BROWSER)
        sys.exit(3)
    if a.chrome and not os.access(a.chrome, os.X_OK):
        print(NO_BROWSER)
        sys.exit(3)
    with sync_playwright() as pw:
        try:
            b = launch(pw, a.chrome, out.parent / (out.name + '_browser_home'))
        except Exception as x:  # the browser would not start here
            print(NO_BROWSER + f' ({type(x).__name__})')
            sys.exit(3)
        pg = b.new_page(viewport={'width': 1500, 'height': 1560 if a.plant == 'tall' else 1500}, device_scale_factor=2, offline=True)
        pg.set_content(doc)
        pg.evaluate('document.fonts.ready')
        m = pg.evaluate(MEASURE, KEEP)
        if a.measure:
            print(json.dumps(m))
        if a.render:
            (out / 'figure.png').write_bytes(pg.screenshot())
        b.close()


if __name__ == '__main__':
    main()
