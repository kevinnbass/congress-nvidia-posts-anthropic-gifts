"""Draws the card from elements.tsv (the rows marked drawn yes): writes figure.html, the page the picture is rendered from, with the
fonts written into it. With --measure it opens that page in Chrome through Playwright for Python and tests it without writing a
picture; with --render it makes the same tests and writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).

The card: a kicker, a headline and a sub-head; on the left, under one column head, three rows, each a dark bar, the section's label and
the bill's own words in quotation marks; on the right, set apart in a grey column, who names the bill in lobbying reports and what the
bill covers; the foot.

The tests, on the page as the browser lays it out:
- layout: every drawn text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two
  texts' boxes overlapping (boxes, not ink); nothing outside the page and no box overflowing; no text in more lines than LINES allows
  (the headline at most 3, the sub-head at most 3), the foot at most 4 lines; the rows and the column at least 60% of the page's height;
- no break: each run of NO_BREAK (a bill's number, a section number, a date, a quarter, an export classification number, and a cut mark that ends a text with the word
  before it) stands on one line;
- read back: the text the browser shows for each element equals its text in elements.tsv, character for character;
- the bill's words are the largest text after the headline: each quotation row larger than every text but the headline;
- the column stands apart: at least 40 pixels between the rows' texts and the column, over the column's height;
- no money: no drawn text holds a dollar sign.
It writes layout.tsv (one line per text). --plant NAME adds one fault to the page (overlap, small, lines, break, text, quotesize, apart,
money, wide, overflow, outside, footlines, share), so that a test can be shown to refuse it.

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
INK, MUTED, RULE, RED, COL, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#ebe8e1', '#f7f4ee'
MIN_AT_560 = 8.5
NO_BREAK = [r'S\. [0-9]+', r'H\.R\. [0-9]+', r'(?:SEC|Sec)\. [0-9]+(?:\([0-9a-zA-Z]+\))*', r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}',
            r'20[0-9]{2} Q[1-4]', r'\(Q[1-4](?:, Q[1-4])?\)', r'[0-9]A[0-9]{3}(?:\.z)?', r'42 to 0', r'180 days', r'\w+ \.\.\."$']
LINES = {'kicker': 1, 'h1': 3, 'sub': 3, 'col.bill': 1, 'r1.sec': 1, 'r2.sec': 1, 'r3.sec': 1, 'r1.q': 5, 'r2.q': 5, 'r3.q': 4,
         'side.head': 1, 'side.a': 2, 'side.b': 4, 'side.dh': 1, 'side.c': 4, 'side.d': 13}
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
    for i in ('r1', 'r2', 'r3'):
        rows += (f'<section class="row" data-row="{i}"><div class="bar" data-mark="{i}.bar"></div>'
                 f'<div class="rt" data-col="{i}">{t(i + ".sec", "sec")}{t(i + ".q", "qt")}</div></section>')
    extra = {'overlap': '.foot{position:relative;top:-160px}', 'small': '[data-el="F.notice"]{font-size:17px !important}',
             'break': '.nb{white-space:normal !important}[data-el="side.a"]{width:70px}', 'lines': '',
             'quotesize': '[data-el="side.c"]{font-size:40px !important}', 'apart': '.body{gap:20px !important}',
             'text': '', 'money': '', '': '', 'wide': '[data-el="F.notice"]{width:1700px !important;flex:none}',
             'overflow': '.foot{max-height:40px;overflow:hidden}', 'outside': '.foot{position:relative;top:140px}',
             'footlines': '', 'share': '.body{flex:0 0 700px !important}'}[plant]
    if plant == 'money':
        E = dict(E, **{'F.nogift': E['F.nogift'] + ' $1,000'})
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{position:relative;width:1500px;height:1500px;padding:34px 46px 24px;display:flex;flex-direction:column}}
.kicker{{font-weight:800;letter-spacing:1.5px;color:{MUTED};margin-bottom:12px}}
.h1{{font-weight:800;line-height:1.12;letter-spacing:-0.5px}}
.sub{{font-weight:700;line-height:1.25;margin-top:14px;color:{RED}}}
.body{{position:relative;flex:1 1 auto;display:flex;gap:40px;margin-top:30px;margin-bottom:20px}}
.rows{{flex:1 1 auto;display:flex;flex-direction:column;min-width:0}}
.colhead{{font-weight:800;letter-spacing:1.5px;color:{INK};margin-bottom:8px}}
.row{{flex:1 1 auto;display:flex;gap:26px;border-top:2px solid {RULE};padding-top:14px}}
.bar{{width:14px;flex:none;background:{INK};border-radius:3px;margin-bottom:20px}}
.rt{{min-width:0;flex:1 1 auto}}
.sec{{font-weight:800;letter-spacing:1px;color:{RED};margin-bottom:8px}}
.qt{{font-weight:700;line-height:1.24}}
.side{{position:relative;width:400px;flex:none;background:{COL};border-top:10px solid {INK};padding:22px 24px}}
.sidehead{{font-weight:800;letter-spacing:1.5px;color:{INK};margin-bottom:10px}}
.sidetxt{{font-weight:700;line-height:1.25;margin-bottom:14px}}
.sidecount{{font-weight:800;line-height:1.2;color:{RED};margin-bottom:20px}}
.siderule{{height:2px;background:{RULE};margin:0 0 12px}}
.sidehead2{{font-weight:800;letter-spacing:1.5px;color:{INK};margin:6px 0 8px}}
.sidequote{{font-weight:400;line-height:1.25}}
.nb{{white-space:nowrap}}
.foot{{border-top:2px solid {RULE};padding-top:8px;line-height:1.28}}
.fr{{display:flex;gap:18px}}
.fb{{font-weight:700}} .fx{{color:{MUTED}}} .fn{{white-space:nowrap;color:{MUTED}}}
{extra}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('kicker', 'kicker')}{t('h1', 'h1')}{t('sub', 'sub')}</div>
<div class="body" data-mark="body">
<div class="rows" data-col="rows">{t('col.bill', 'colhead')}{rows}</div>
<div class="side" data-col="side" data-mark="side">{t('side.head', 'sidehead')}{t('side.a', 'sidetxt')}{t('side.b', 'sidetxt')}{t('side.c', 'sidecount')}<div class="siderule" data-mark="side.rule"></div>{t('side.dh', 'sidehead2')}{t('side.d', 'sidequote')}</div>
</div>
<div class="foot" data-col="0">{t('F.caution', 'fb')}{t('F.nogift', 'fx')}<div class="fr">{t('F.notice', 'fn')}{t('F.sources', 'fx')}</div></div>
</div></body></html>
"""
    if plant == 'text':
        doc = doc.replace('180 days', '90 days', 1)
    return doc


TESTS = """([lines, footLines]) => {
  const out = [], bad = [];
  const near = x => Math.floor(x + 0.5);
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1) bad.push('page overflows by ' + (wrap.scrollHeight - wrap.clientHeight) + ' px');
  for (const r of document.querySelectorAll('.row, .side, .foot, .rows, .body')) if (r.scrollHeight > r.clientHeight + 1) bad.push('overflow down: ' + r.textContent.slice(0, 40));
  const els = [...document.querySelectorAll('[data-el]')];
  const text = {};
  const tops = e => { const rg = document.createRange(); rg.selectNodeContents(e); const t = [];
    for (const x of rg.getClientRects()) { const v = near(x.top); if (x.width > 0.5 && !t.some(u => Math.abs(u - v) < 6)) t.push(v); } return t; };
  const footTops = [];
  for (const e of els) {
    text[e.dataset.el] = e.textContent;
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const tt = tops(e);
    const fs = parseFloat(getComputedStyle(e).fontSize);
    out.push([e.dataset.el, fs, near(r.left), near(r.top), near(r.width), near(r.height), near(col.width), tt.length]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.bottom > 1500 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    const allowed = lines[e.dataset.el] || 3;
    if (tt.length > allowed) bad.push('more lines than allowed: ' + e.dataset.el + ' ' + tt.length + ' > ' + allowed);
    if (e.dataset.el.startsWith('F.')) for (const v of tt) if (!footTops.some(u => Math.abs(u - v) < 6)) footTops.push(v);
    if (/\\$/.test(e.textContent)) bad.push('a dollar sign drawn: ' + e.dataset.el);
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
  const F = Object.fromEntries(out.map(x => [x[0], x[1]]));
  const q = Math.min(F['r1.q'], F['r2.q'], F['r3.q']);
  const others = out.filter(x => !['h1', 'r1.q', 'r2.q', 'r3.q'].includes(x[0])).map(x => x[1]);
  if (!(q > Math.max(...others) && F['h1'] > q)) bad.push('the bill\\'s words are not the largest text after the headline');
  const body = document.querySelector('.body').getBoundingClientRect(), side = document.querySelector('.side').getBoundingClientRect();
  const share = body.height / 1500;
  if (share < 0.6) bad.push('the rows and the column take ' + (share * 100).toFixed(1) + '% of the height, under 60%');
  const rowsRight = Math.max(...els.filter(e => e.closest('.rows')).map(e => e.getBoundingClientRect().right));
  const gap = side.left - rowsRight;
  if (gap < 40) bad.push('the column stands ' + gap.toFixed(0) + ' px from the rows\\' texts, under 40');
  return [out, bad, wrap.scrollHeight, text, nb, share, gap, footTops.length];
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
    ap.add_argument('--plant', default='', choices=['', 'overlap', 'small', 'lines', 'break', 'text', 'quotesize', 'apart', 'money', 'wide', 'overflow',
                                                    'outside', 'footlines', 'share'])
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made = ['figure.html'] + (['layout.tsv'] if (a.measure or a.render) else []) + (['figure.png'] if a.render else [])
    for n in made:
        if (out / n).exists():
            sys.exit(f'refused: {out / n} exists')
    rows = [r for r in tsv(FOLDER / 'elements.tsv') if r['drawn'] == 'yes']
    E = {r['element_id']: r['text'] for r in rows}
    sizes = {r['element_id']: float(r['size_px_on_1500']) for r in rows}
    lines = dict(LINES)
    if a.plant == 'lines':
        lines['sub'] = 2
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
        res, bad, height, text, nb, share, gap, nfoot = pg.evaluate(TESTS, [lines, FOOT_LINES - (1 if a.plant == 'footlines' else 0)])
        if not ok:
            bad.append('fonts not applied')
        png = pg.screenshot(animations='disabled') if a.render else None
        b.close()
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
    hl = {r[0]: r[7] for r in res}
    msg = (f'build: wrote figure.html ({len(E)} texts); browser {version}; {len(res)} texts measured, page content height {height} of 1500, '
           f'headline {hl.get("h1")} lines, sub-head {hl.get("sub")}, foot {nfoot}; the rows and the column {share:.1%} of the height; '
           f'the column {gap:.0f} px apart; smallest read at 560 px {min(r[1] for r in res) * 560 / 1500:.2f} px, {nb} runs kept on one line, {len(bad)} faults')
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
