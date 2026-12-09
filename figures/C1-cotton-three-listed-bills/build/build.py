"""Draws the card from elements.tsv (the rows marked drawn yes): writes figure.html, the page the picture is rendered from, with the
fonts written into it. With --measure it opens that page in Chrome through Playwright for Python and tests it without writing a
picture; with --render it makes the same tests and writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).

The card: a headline and a sub-head; on the left, the three bills, one row each in bill-number order (number, title, the steps the bill
record prints as dots joined by a line, and who names the bill by number), with one line under the three rows; on the right, set apart
by paper, one tile: the sponsor's figure.

The tests, on the page as the browser lays it out:
- layout: every drawn text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two
  texts' boxes overlapping (boxes, not ink); nothing outside the page; no text in more lines than LINES allows; the headline at most
  3 lines, the sub-head at most 3, the foot at most 4; the block of the bills and the tile at least 60% of the page's height;
- no break: each run of NO_BREAK (a bill's number, a dollar amount, a date, a quarter, "3 of the 34", "11th of 100") stands on one line;
- read back: the text the browser shows for each element equals its text in elements.tsv, character for character;
- colour: the one text drawn in red at a size over 40 pixels is the sponsor's figure (side.fig);
- the tile stands apart: between the bills' column and the tile, over the tile's height, at least 40 pixels hold no text and no mark,
  and no mark of a bill row reaches into the tile;
- no date in the tile;
- the steps: in each row one dot per drawn step, left to right in the order of their dates; each line between two dots lies between them
  at their height.
It writes layout.tsv (one line per text) and marks.tsv (one line per dot and line). --plant NAME adds one fault to the page (overlap,
small, lines, break, red, text, connector, moved, tiledate), so that a test can be shown to refuse it.

Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --render] [--chrome <path to the browser>] [--plant NAME]
Writes only new files in --outdir (it refuses a file that exists) and removes nothing; with --measure or --render it also makes a
folder browser_home in --outdir (the browser's own settings). Exit codes: 0 done; 1 a test failed; 3 no browser.
"""
import argparse
import os
import re
import struct
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
INK, MUTED, RULE, RED, TINT, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#f8e1d8', '#f7f4ee'
MIN_AT_560 = 8.5
MONTH = r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}'
NO_BREAK = [r'S\. ?[0-9]+', r'\$[0-9][0-9,]*', MONTH, r'20[0-9]{2} Q[1-4]', r'\(Q[1-4](?:, Q[1-4])?\)', r'[0-9]+ of the [0-9]+',
            r'[0-9]+(?:st|nd|rd|th) of [0-9]+']
LINES = {'h1': 3, 'sub': 3, 'col.bill': 1, 'clients': 2, 'side.head': 1, 'side.fig': 1, 'side.place': 1, 'side.who': 3, 'side.key': 3}
FOOT_LINES = 4
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'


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


def marked(s):
    """The text, escaped, with each run of NO_BREAK in a span that the page does not let break."""
    spans = []
    for pat in NO_BREAK:
        for m in re.finditer(pat, s):
            if not any(a < m.end() and m.start() < b for a, b in spans):
                spans.append((m.start(), m.end()))
    out, i = '', 0
    for a, b in sorted(spans):
        out += escape(s[i:a], quote=False) + '<span class="nb">' + escape(s[a:b], quote=False) + '</span>'
        i = b
    return out + escape(s[i:], quote=False)


def page(E, sizes, plant=''):
    def t(k, cls):
        return f'<div class="{cls}" style="font-size:{sizes[k]}px" data-el="{k}">{marked(E[k])}</div>'
    rows = ''
    for i in (1, 2, 3):
        steps = sorted({int(k.split('.')[1][2:]) for k in E if k.startswith(f'r{i}.st') and k.endswith('.d')})
        path = ''
        for j in steps:
            path += (f'<div class="st"><div class="dot" data-mark="r{i}.dot{j}"></div><div class="stt">{t(f"r{i}.st{j}.d", "std")}'
                     f'{t(f"r{i}.st{j}.w", "stw")}</div></div>')
            if j != steps[-1]:
                path += f'<div class="ln" data-mark="r{i}.line{j}"></div>'
        rows += (f'<section class="row" data-row="{i}"><div class="lab">{t(f"r{i}.num", "num")}{t(f"r{i}.title", "ttl")}</div>'
                 f'<div class="path">{path}</div>{t(f"r{i}.named", "wh")}</section>')
    connector = '<div data-mark="planted.connector" style="position:absolute;left:300px;width:900px;top:200px;height:6px;background:#1b211e"></div>' if plant == 'connector' else ''
    tiledate = '<div class="sidetxt" style="font-size:24px" data-el="planted.date">Oct. 28, 2026</div>' if plant == 'tiledate' else ''
    extra = {'overlap': '.foot{margin-top:-120px}', 'small': '[data-el="F.notice"]{font-size:17px !important}',
             'break': '.nb{white-space:normal !important}[data-el="side.place"]{width:60px}', 'red': '[data-el="col.bill"]{font-size:44px !important;color:#c8321f !important}',
             'moved': '[data-mark="r2.dot1"]{position:relative;left:-330px}', 'lines': '', 'text': '', 'connector': '', 'tiledate': '', '': ''}[plant]
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{position:relative;width:1500px;height:1500px;padding:40px 46px 22px;display:flex;flex-direction:column}}
.h1{{font-weight:800;line-height:1.1;letter-spacing:-1px}}
.sub{{font-weight:700;line-height:1.24;margin-top:14px;color:{INK}}}
.body{{position:relative;flex:1 1 auto;display:flex;gap:56px;margin-top:30px;margin-bottom:22px}}
.bills{{flex:1 1 auto;display:flex;flex-direction:column;min-width:0}}
.colhead{{font-weight:800;letter-spacing:1.5px;color:{MUTED};margin-bottom:10px}}
.row{{flex:1 1 auto;border-top:3px solid {INK};padding-top:14px}}
.lab{{display:flex;gap:16px;align-items:baseline}}
.num{{font-weight:800;white-space:nowrap}}
.ttl{{font-weight:700;line-height:1.15}}
.path{{display:flex;align-items:flex-start;margin-top:18px}}
.st{{display:flex;gap:10px;align-items:flex-start;max-width:270px;flex:0 1 auto}}
.dot{{width:22px;height:22px;border-radius:11px;background:{INK};flex:none;margin-top:2px}}
.ln{{height:6px;flex:1 1 auto;min-width:24px;background:{INK};margin:10px 12px 0}}
.std{{font-weight:800;line-height:1.15}}
.stw{{font-weight:400;line-height:1.18}}
.wh{{font-weight:700;line-height:1.24;margin-top:16px}}
.under{{border-top:3px solid {INK};padding-top:12px}}
.cl{{font-weight:700;line-height:1.24}}
.tile{{position:relative;width:484px;flex:none;align-self:flex-start;background:{TINT};border-top:10px solid {RED};padding:30px 30px 34px}}
.sidehead{{font-weight:800;letter-spacing:1.5px;color:{RED};margin-bottom:14px}}
.fig{{font-weight:800;color:{RED};letter-spacing:-4px;line-height:1.05}}
.place{{font-weight:800;margin:12px 0 26px}}
.sidetxt{{font-weight:700;line-height:1.24;margin-bottom:22px}}
.key{{font-weight:800;line-height:1.22}}
.nb{{white-space:nowrap}}
.foot{{border-top:2px solid {RULE};padding-top:8px;line-height:1.28}}
.fr{{display:flex;gap:26px}}
.fb{{font-weight:700;white-space:nowrap}} .fx{{color:{MUTED}}} .fn{{white-space:nowrap;color:{MUTED}}}
{extra}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1', 'h1')}{t('sub', 'sub')}</div>
<div class="body" data-mark="body">
<div class="bills" data-col="bills">{t('col.bill', 'colhead')}{rows}<div class="under">{t('clients', 'cl')}</div></div>
<div class="tile" data-col="tile" data-mark="tile">{t('side.head', 'sidehead')}{t('side.fig', 'fig')}{t('side.place', 'place')}{t('side.who', 'sidetxt')}{t('side.key', 'key')}{tiledate}</div>
{connector}</div>
<div class="foot" data-col="0"><div class="fr">{t('F.c1', 'fb')}{t('F.c2', 'fb')}</div>{t('F.roster', 'fx')}<div class="fr">{t('F.notice', 'fn')}{t('F.sources', 'fx')}</div></div>
</div></body></html>
"""
    if plant == 'text':
        doc = doc.replace('>11th of 100<', '>10th of 100<', 1)
    return doc


TESTS = """([lines, footLines, red, dates]) => {
  const out = [], bad = [], marks = [];
  const near = x => Math.floor(x + 0.5);
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1) bad.push('page overflows by ' + (wrap.scrollHeight - wrap.clientHeight) + ' px');
  for (const r of document.querySelectorAll('.row, .tile, .foot, .bills')) if (r.scrollHeight > r.clientHeight + 1) bad.push('overflow down: ' + r.textContent.slice(0, 40));
  const els = [...document.querySelectorAll('[data-el]')];
  const text = {};
  const tops = e => { const rg = document.createRange(); rg.selectNodeContents(e); const t = [];
    for (const x of rg.getClientRects()) { const v = near(x.top); if (x.width > 0.5 && !t.some(u => Math.abs(u - v) < 6)) t.push(v); } return t; };
  const footTops = [];
  for (const e of els) {
    text[e.dataset.el] = e.textContent;
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const tt = tops(e);
    const st = getComputedStyle(e), fs = parseFloat(st.fontSize);
    out.push([e.dataset.el, fs, near(r.left), near(r.top), near(r.width), near(r.height), near(col.width), tt.length]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.bottom > 1500 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    const allowed = lines[e.dataset.el] || 3;
    if (tt.length > allowed) bad.push('more lines than allowed: ' + e.dataset.el + ' ' + tt.length + ' > ' + allowed);
    if (st.color.replace(/ /g, '') === red && fs > 40 && e.dataset.el !== 'side.fig') bad.push('a second large red text: ' + e.dataset.el);
    if (e.dataset.el.startsWith('F.')) for (const v of tt) if (!footTops.some(u => Math.abs(u - v) < 6)) footTops.push(v);
    if (e.closest('.tile') && new RegExp(dates).test(e.textContent)) bad.push('a date in the tile: ' + e.dataset.el);
  }
  if (footTops.length > footLines) bad.push('the foot has ' + footTops.length + ' lines, over ' + footLines);
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const x = els[a].getBoundingClientRect(), y = els[b].getBoundingClientRect();
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  let nb = 0;
  for (const s of document.querySelectorAll('.nb')) {
    nb++;
    const t = []; for (const x of s.getClientRects()) { const v = near(x.top); if (x.width > 0.5 && !t.some(u => Math.abs(u - v) < 6)) t.push(v); }
    if (t.length !== 1) bad.push('broken across lines: "' + s.textContent + '" in ' + s.closest('[data-el]').dataset.el);
  }
  // the marks, read back from the page
  for (const m of document.querySelectorAll('[data-mark]')) { const b = m.getBoundingClientRect(); marks.push([m.dataset.mark, near(b.left), near(b.top), near(b.width), near(b.height)]); }
  const M = Object.fromEntries(marks.map(x => [x[0], x]));
  const body = M['body'], tile = M['tile'], bills = document.querySelector('.bills').getBoundingClientRect();
  const share = body[4] / 1500;
  if (share < 0.6) bad.push('the bills and the tile take ' + (share * 100).toFixed(1) + '% of the height, under 60%');
  // the tile apart: the gap between the bills' column and the tile holds nothing, over the tile's height
  const gapL = Math.max(bills.right, ...els.filter(e => !e.closest('.tile') && !e.closest('.foot') && e.closest('.body')).map(e => e.getBoundingClientRect().right));
  const gap = tile[1] - gapL;
  if (gap < 40) bad.push('the tile stands ' + gap.toFixed(0) + ' px from the bills, under 40');
  for (const x of marks) {
    if (x[0] === 'body' || x[0] === 'tile') continue;
    const r = {left: x[1], top: x[2], right: x[1] + x[3], bottom: x[2] + x[4]};
    if (r.right > gapL + 1 && r.left < tile[1] + tile[3] && r.bottom > tile[2] && r.top < tile[2] + tile[4] && !x[0].startsWith('tile')) bad.push('a mark reaches between the bills and the tile, or into the tile: ' + x[0]);
  }
  // the steps: one dot per drawn step, left to right in date order; each line between its two dots, at their height
  for (const row of document.querySelectorAll('.row')) {
    const i = row.dataset.row;
    const dots = marks.filter(x => x[0].startsWith('r' + i + '.dot'));
    const ds = [...row.querySelectorAll('[data-el$=".d"]')].map(e => e.dataset.el);
    if (dots.length !== ds.length) bad.push('row ' + i + ': ' + dots.length + ' dots for ' + ds.length + ' steps');
    for (let j = 1; j < dots.length; j++) if (!(dots[j][1] > dots[j - 1][1] + dots[j - 1][3])) bad.push('row ' + i + ': dot ' + j + ' not right of dot ' + (j - 1));
    for (let j = 0; j + 1 < dots.length; j++) {
      const l = M['r' + i + '.line' + j];
      if (!l) { bad.push('row ' + i + ': no line between dots ' + j + ' and ' + (j + 1)); continue; }
      if (l[1] < dots[j][1] + dots[j][3] || l[1] + l[3] > dots[j + 1][1]) bad.push('row ' + i + ': line ' + j + ' not between its dots');
      const mid = l[2] + l[4] / 2;
      if (mid < dots[j][2] || mid > dots[j][2] + dots[j][4]) bad.push('row ' + i + ': line ' + j + ' not at the dots\\' height');
    }
  }
  return [out, bad, wrap.scrollHeight, text, nb, marks, share, gap, footTops.length];
}"""


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return struct.unpack('>II', data[16:24])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    ap.add_argument('--plant', default='', choices=['', 'overlap', 'small', 'lines', 'break', 'red', 'text', 'connector', 'moved', 'tiledate'])
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made = ['figure.html'] + (['layout.tsv', 'marks.tsv'] if (a.measure or a.render) else []) + (['figure.png'] if a.render else [])
    for n in made:
        if (out / n).exists():
            sys.exit(f'refused: {out / n} exists')
    rows = [r for r in tsv(FOLDER / 'elements.tsv') if r['drawn'] == 'yes']
    E = {r['element_id']: r['text'] for r in rows}
    sizes = {r['element_id']: float(r['size_px_on_1500']) for r in rows}
    lines = dict(LINES)
    if a.plant == 'lines':
        lines['sub'] = 2
    # the steps' dates as the record prints them, in the order drawn: each row's dates must not go back in time
    rec = {r['id']: r['value'] for r in tsv(FOLDER / 'record.tsv')}
    order_bad = []
    for i in (1, 2, 3):
        ks = sorted(k for k in E if k.startswith(f'r{i}.st') and k.endswith('.d'))
        vals = [rec.get(f'r{i}.{k.split(".")[1]}.date', '') for k in ks]
        if '' in vals or vals != sorted(vals):
            order_bad.append(f'row {i}: the drawn steps are not in the record\'s date order or a step has no record row: {vals}')
    doc = page(E, sizes, a.plant)
    with open(out / 'figure.html', 'x') as f:
        f.write(doc)
    if not (a.measure or a.render):
        print(f'build: wrote figure.html ({len(E)} texts)')
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(NO_BROWSER)
        return 3
    if a.chrome and not (os.path.isfile(a.chrome) and os.access(a.chrome, os.X_OK)):
        print(NO_BROWSER + f' ({a.chrome} is not there)')
        return 3
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    kw = {'args': ['--headless=new', '--disable-crash-reporter'],
          'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if a.chrome:
        kw['executable_path'] = a.chrome
    with sync_playwright() as pw:
        b = pw.chromium.launch(**kw)
        version = b.version
        pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        pg.set_content(doc)
        ok = pg.evaluate("""async () => { const ws=[400,700,800]; await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Card Inter"'))); await document.fonts.ready; return ws.every(w=>document.fonts.check(w+' 24px "Card Inter"')); }""")
        res, bad, height, text, nb, marks, share, gap, nfoot = pg.evaluate(TESTS, [lines, FOOT_LINES, 'rgb(200,50,31)', MONTH])
        if not ok:
            bad.append('fonts not applied')
        png = pg.screenshot(animations='disabled') if a.render else None
        b.close()
    bad = order_bad + bad
    for el, fs, *_ in res:
        if fs * 560 / 1500 < MIN_AT_560 - 1e-9:
            bad.append('too small at 560 pixels: %s %.2f px' % (el, fs * 560 / 1500))
    for k, s in E.items():
        if text.get(k) != s:
            bad.append('read back differs from elements.tsv: ' + k)
    with open(out / 'layout.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tlines\n')
        for r in res:
            f.write('\t'.join(str(x) for x in [r[0], r[1], '%.2f' % (r[1] * 560 / 1500)] + r[2:]) + '\n')
    with open(out / 'marks.tsv', 'x') as f:
        f.write('mark\tleft\ttop\twidth\theight\n')
        for m in marks:
            f.write('\t'.join(str(x) for x in m) + '\n')
    hl = {r[0]: r[7] for r in res}
    msg = (f'build: wrote figure.html ({len(E)} texts); browser {version}; {len(res)} texts measured, page content height {height} of 1500, '
           f'headline {hl.get("h1")} lines, sub-head {hl.get("sub")}, foot {nfoot}; the bills and the tile {share:.1%} of the height; '
           f'the tile {gap:.0f} px apart; smallest read at 560 px {min(r[1] for r in res) * 560 / 1500:.2f} px, {nb} runs kept on one line, {len(bad)} faults')
    if png is not None and not bad:
        w_h = png_size(png)
        if w_h != (3000, 3000):
            bad.append(f'picture is {w_h}, not 3000 by 3000')
        else:
            with open(out / 'figure.png', 'xb') as f:
                f.write(png)
            msg += '; figure.png 3000 by 3000'
    print(msg)
    for x in bad:
        print('  FAULT', x)
    print('build:', 'PASS' if not bad else 'FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
