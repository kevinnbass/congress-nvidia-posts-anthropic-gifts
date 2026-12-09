"""Draws the card from elements.tsv (the rows marked drawn yes): writes figure.html, the page the picture is rendered from, with the
fonts written into it. With --measure it opens that page in Chrome through Playwright for Python and tests it without writing a
picture; with --render it makes the same tests and then writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).

The tests, on the page as the browser lays it out:
- layout: every drawn text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column; no two
  texts' boxes overlapping (boxes, not ink); nothing outside its row or the page; no text in more lines than LINES allows;
- no break: each run of NO_BREAK (the bill's number, dollar amounts, dates, "149 of the 431", the exponent 10^26, a number of hours,
  and each numbered Covered Subject Area with its name) that a text holds stands on one line;
- read back: the text the browser shows for each element equals its text in elements.tsv, character for character, and the exponent
  is drawn flat (no raised or lowered numeral anywhere on the page);
- colour: the one text drawn in red at a size over 40 pixels is the sponsor's amount (r1.num);
- the sponsor's row: no line, border or other mark between it and the row under it (the border between them is drawn in no colour).
It writes layout.tsv (one line per text). --plant NAME adds one fault to the page (overlap, small, lines, break, raise, red, rule,
text, areas), so that a test can be shown to refuse it.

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
CLASS = {'h1': 'h1', 'sub': 'sub', 'r1.name': 'big', 'r1.num': 'num', 'r1.unit': 'mid', 'r1.rank': 'mid', 'r1.base': 'sm',
         'r2.lda_label': 'lab', 'foot1': 'f1', 'foot1b': 'f1', 'foot2': 'fx', 'foot3': 'fx', 'foot4': 'fx'}
QUOTED = ('r2.record', 'r2.lda', 'r3.fm', 'r4.order', 'r5.bar')
LINES = {'h1': 3, 'sub': 2, 'r1.label': 2, 'r1.name': 1, 'r1.num': 1, 'r1.unit': 2, 'r1.rank': 1, 'r1.base': 2,
         'r2.label': 4, 'r2.record': 2, 'r2.clients': 2, 'r2.lda_label': 1, 'r2.lda': 3, 'r2.where': 2,
         'r3.label': 3, 'r3.fm': 3, 'r3.count': 3, 'r4.label': 4, 'r4.order': 4, 'r4.crim': 3, 'r4.civil': 3, 'r4.incident': 3,
         'r5.label': 4, 'r5.bar': 4, 'r5.areas': 2, 'r5.keeps': 3, 'foot1': 1, 'foot1b': 1, 'foot2': 1, 'foot3': 1, 'foot4': 3}
NO_BREAK = [r'H\.R\. ?9925', r'\$[0-9][0-9,]*', r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}',
            r'[0-9]+ of the [0-9]+', r'10\^26', r'[0-9]+ hours', r'\([0-9]\) "[^"]*"']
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
    def t(k):
        if k not in E:
            return ''
        cls = CLASS.get(k, 'lab' if k.endswith('.label') else 'sm')
        text = marked(E[k])
        if plant == 'raise' and k == 'r3.fm':
            text = text.replace('10^26', '10<sup>26</sup>')
        h = f'<div class="{cls}" style="font-size:{sizes[k]}px" data-el="{k}">{text}</div>'
        return f'<div class="qbar">{h}</div>' if k in QUOTED else h
    rows = [
        ('1', f'<div class="spon">{t("r1.num")}<div class="sponr">{t("r1.name")}{t("r1.unit")}{t("r1.rank")}{t("r1.base")}</div></div>'),
        ('2', t('r2.record') + t('r2.clients') + t('r2.lda_label') + t('r2.lda') + t('r2.where')),
        ('3', t('r3.fm') + t('r3.count')),
        ('4', t('r4.order') + t('r4.crim') + t('r4.civil') + t('r4.incident')),
        ('5', t('r5.bar') + t('r5.areas') + t('r5.keeps')),
    ]
    body = ''.join(f'<section class="row" data-row="{n}"><div data-col="1">{t("r%s.label" % n)}</div><div data-col="2">{b}</div></section>' for n, b in rows)
    extra = {'overlap': '.foot{margin-top:-140px}', 'small': '[data-el="foot3"]{font-size:17px !important}',
             'break': '.nb{white-space:normal !important}[data-el="r1.base"]{width:40px}', 'red': '[data-el="r4.label"]{font-size:60px !important}',
             'rule': '[data-row="2"]{border-top-color:#1b211e !important}', 'areas': '.nb{white-space:normal !important}',
             'lines': '', 'raise': '', 'text': '', '': ''}[plant]
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:28px 50px 14px;display:flex;flex-direction:column}}
.h1{{font-weight:800;line-height:1.1;letter-spacing:-1px;padding-bottom:5px}}
.sub{{font-weight:700;color:{MUTED};line-height:1.25}}
.subs{{padding-bottom:5px}}
.row{{flex:1 1 auto;display:grid;grid-template-columns:180px minmax(0,1fr);border-top:4px solid {INK};padding:2px 0;gap:18px}}
.row[data-row="1"]{{background:{TINT}}}
.row[data-row="2"]{{border-top-color:transparent}}
.row > div > div{{margin-bottom:2px}}
.lab{{font-weight:800;letter-spacing:1px;color:{RED};line-height:1.2}}
.big{{font-weight:800;line-height:1.1}}
.q{{font-weight:800;line-height:1.15;letter-spacing:-.4px}}
.qbar{{border-left:8px solid {RED};padding-left:14px;margin:2px 0 4px}}
.sm{{font-weight:700;color:{INK};line-height:1.18}}
.num{{font-weight:800;color:{RED};line-height:1.2;letter-spacing:-3px}}
.mid{{font-weight:800;line-height:1.15}}
.spon{{display:flex;gap:28px;align-items:center}}
.nb{{white-space:nowrap}}
.foot{{border-top:2px solid {RULE};padding-top:6px;line-height:1.22}}
.foot .f1{{font-weight:700}} .foot .fx{{color:{MUTED}}}
{extra}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0">{t('h1')}<div class="subs">{t('sub')}</div></div>
{body}
<div class="foot" data-col="0">{t('foot1')}{t('foot1b')}{t('foot2')}{t('foot3')}{t('foot4')}</div>
</div></body></html>
"""
    if plant == 'text':
        doc = doc.replace('second among House members', 'first among House members', 1)
    return doc


TESTS = """([lines, red]) => {
  const out = [], bad = [];
  const near = x => Math.floor(x + 0.5);
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1) bad.push('page overflows by ' + (wrap.scrollHeight - wrap.clientHeight) + ' px');
  for (const r of document.querySelectorAll('.row, .foot')) if (r.scrollHeight > r.clientHeight + 1) bad.push('overflow down: ' + r.textContent.slice(0, 40));
  const els = [...document.querySelectorAll('[data-el]')];
  const text = {};
  for (const e of els) {
    text[e.dataset.el] = e.textContent;
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const rg = document.createRange(); rg.selectNodeContents(e);
    const tops = []; for (const x of rg.getClientRects()) { const v = near(x.top); if (x.width > 0.5 && !tops.some(t => Math.abs(t - v) < 6)) tops.push(v); }
    const st = getComputedStyle(e), fs = parseFloat(st.fontSize);
    out.push([e.dataset.el, fs, near(r.left), near(r.top), near(r.width), near(r.height), near(col.width), tops.length]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.bottom > 1500 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
    if (tops.length > lines[e.dataset.el]) bad.push('more lines than allowed: ' + e.dataset.el + ' ' + tops.length + ' > ' + lines[e.dataset.el]);
    if (st.color.replace(/ /g, '') === red && fs > 40 && e.dataset.el !== 'r1.num') bad.push('a second large red text: ' + e.dataset.el);
  }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const x = els[a].getBoundingClientRect(), y = els[b].getBoundingClientRect();
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + els[a].dataset.el + ' and ' + els[b].dataset.el);
  }
  let nb = 0;
  for (const s of document.querySelectorAll('.nb')) {
    nb++;
    const tops = []; for (const x of s.getClientRects()) { const v = near(x.top); if (x.width > 0.5 && !tops.some(t => Math.abs(t - v) < 6)) tops.push(v); }
    if (tops.length !== 1) bad.push('broken across lines: "' + s.textContent + '" in ' + s.closest('[data-el]').dataset.el);
  }
  for (const e of document.querySelectorAll('[data-el] *')) {
    const va = getComputedStyle(e).verticalAlign;
    if (e.tagName === 'SUP' || e.tagName === 'SUB' || (va !== 'baseline')) bad.push('a raised or lowered numeral in ' + e.closest('[data-el]').dataset.el);
  }
  const r1 = document.querySelector('[data-row="1"]'), r2 = document.querySelector('[data-row="2"]');
  const s1 = getComputedStyle(r1), s2 = getComputedStyle(r2);
  const seen = (w, c) => parseFloat(w) > 0 && !/rgba\\(.*, 0\\)$/.test(c) && c !== 'transparent';
  if (seen(s1.borderBottomWidth, s1.borderBottomColor) || seen(s2.borderTopWidth, s2.borderTopColor)) bad.push('a line between the sponsor\\'s row and the row under it');
  return [out, bad, wrap.scrollHeight, text, nb];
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
    ap.add_argument('--plant', default='', choices=['', 'overlap', 'small', 'lines', 'break', 'raise', 'red', 'rule', 'text', 'areas'])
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
        lines['r5.bar'] = 1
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
        res, bad, height, text, nb = pg.evaluate(TESTS, [lines, 'rgb(200,50,31)'])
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
        f.write('element\tfont_px_on_1500\tfont_px_at_560\tleft\ttop\twidth\theight\tcolumn_width\tlines\tlines_allowed\n')
        for r in res:
            f.write('\t'.join(str(x) for x in [r[0], r[1], '%.2f' % (r[1] * 560 / 1500)] + r[2:] + [lines[r[0]]]) + '\n')
    msg = (f'build: wrote figure.html ({len(E)} texts); browser {version}; {len(res)} texts measured, page content height {height} of 1500, '
           f'smallest read at 560 px {min(r[1] for r in res) * 560 / 1500:.2f} px, {nb} runs kept on one line, {len(bad)} faults')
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
