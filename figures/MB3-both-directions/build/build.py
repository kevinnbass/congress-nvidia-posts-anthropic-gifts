"""Builds the picture of this folder from its own files: elements.tsv (every string, its size), record/directions.tsv (which sponsor
tile carries the mark) and record/control_counts.tsv (the squares of the near group: its sponsors in the study). Writes figure.html into --outdir; with --render it
also opens that page in Chrome through Playwright for Python and saves figure.png (3000 by 3000 pixels).
Usage: python3 -I -B build/build.py --outdir <dir> [--render] [--chrome <path to the browser>]   (the picture is 3000 by 3000)
Exit codes: 0 done; 1 the fonts were not applied; 3 no browser (run where Chrome and Playwright for Python are installed).
"""
import argparse
import base64
import html
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FONTS = HERE / 'build' / 'fonts'
NO_BROWSER = 'no browser: Playwright for Python, or the Chrome named with --chrome, was not found'


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


E = [dict(r, id=r['element_id'], size_px_on_1500=int(r['size_px_on_1500'])) for r in tsv(HERE / 'elements.tsv') if r['drawn'] == 'yes']
EL = {e['id']: e for e in E}
HEADLINE = [e['id'] for e in E if e['id'].startswith('headline')][0]
TOPS = {(r['chamber'], r['order']) for r in tsv(HERE / 'record' / 'directions.tsv') if r['panel'].startswith('2') and r['also_in_other_panel'] == 'yes'}
_C = {r['what']: int(r['value']) for r in tsv(HERE / 'record' / 'control_counts.tsv')}
UNITS = {ch: '<div class="u"></div>' * _C[ch + ' sponsors in the study with a gift'] + '<div class="u n"></div>' * (_C[ch + ' sponsors in the study'] - _C[ch + ' sponsors in the study with a gift'])
         for ch in ('House', 'Senate')}

PAGE = 1500  # CSS px; the picture is 3000 by 3000 at device scale 2
BAR_MAX = 96  # CSS px for the largest figure drawn (one scale for both chambers)
CSS = """
@font-face{font-family:I;src:url(data:font/otf;base64,%s);font-weight:400}
@font-face{font-family:I;src:url(data:font/otf;base64,%s);font-weight:700}
@font-face{font-family:I;src:url(data:font/otf;base64,%s);font-weight:800}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1500px;height:1500px}
body{background:#f7f5f0;font-family:I;color:rgb(15,26,36);padding:20px 30px 14px;display:flex;flex-direction:column}
.t{line-height:1.08}
.head{font-weight:800;line-height:1.08}
.sub{color:rgb(80,96,110);margin-top:8px}
.sub+.sub{margin-top:2px}
.soft{color:rgb(80,96,110)}
.b{font-weight:700}
.key{display:flex;flex-wrap:nowrap;white-space:nowrap;gap:0 30px;align-items:center;margin-top:9px}
.kk{display:flex;align-items:center;gap:8px}
.sw{width:30px;height:22px;border:2px solid #c98a0b;background:#f3e3bf}
.sw.zero{background:#fff;border:2px dashed #9a9a9a}
.marks{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between;margin-top:6px}
.panels{display:flex;gap:28px}
.panel{flex:1 1 0;min-width:0}
.ph{display:flex;align-items:baseline;gap:18px;padding-top:6px;border-top:3px solid #3a3a3a}
.bh{font-weight:700;margin-top:5px}
.list{display:grid;grid-template-columns:30px minmax(0,1fr) 222px 142px;column-gap:8px;row-gap:3px;margin-top:4px;align-items:center}
.barc{display:flex;align-items:center;gap:8px}
.bar{height:12px;background:#c98a0b;flex:none}
.billc{display:flex;align-items:center;gap:6px;white-space:nowrap}
.mk{width:16px;height:16px;flex:none;background:#c0392b;transform:rotate(45deg);margin:0 3px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;margin-top:4px}
.tile{background:#f3e3bf;border:2px solid #c98a0b;padding:3px 8px 4px;position:relative}
.tile.zero{background:#fff;border:2px dashed #9a9a9a}
.tile .mark{position:absolute;top:8px;right:8px;width:16px;height:16px;background:#c0392b;transform:rotate(45deg)}
.l1,.l2{display:flex;align-items:baseline;gap:8px;white-space:nowrap}
.l2{margin-top:2px}
.fig{font-weight:800}
.zero .fig{color:rgb(80,96,110)}
.ctl{padding-top:7px;border-top:3px solid #3a3a3a;margin-top:6px}
.cr{display:flex;gap:28px;margin-top:6px}
.cc{flex:1 1 0;min-width:0}
.units{display:flex;flex-wrap:wrap;gap:3px;margin-top:4px}
.u{width:14px;height:14px;background:#c98a0b}
.u.n{background:#fff;outline:1.5px solid #9a9a9a;outline-offset:-1.5px}
.foot{margin-top:6px;padding-top:6px;border-top:1.5px solid #bbb}
.fl{display:flex;flex-wrap:wrap;gap:0 18px}
.foot .t,.cc .soft{line-height:1.13}
""" % tuple(base64.b64encode((FONTS / n).read_bytes()).decode() for n in ('Inter-Regular.otf', 'Inter-Bold.otf', 'Inter-ExtraBold.otf'))


def t(i, cls='', tag='div'):
    e = EL[i]
    return f'<{tag} class="t {cls}" style="font-size:{e["size_px_on_1500"]}px" data-el="{i}">{html.escape(e["text"])}</{tag}>'


def has(i):
    return i in EL


def n_of(ch, side):
    return max(int(e['id'].split('.')[2]) for e in E if e['id'].startswith(f'{ch}.{side}.') and e['id'].split('.')[2].isdigit())


def amount(i):
    return int(EL[i]['text'].replace('$', '').replace(',', ''))


def biggest():
    return max(amount(e['id']) for e in E if e['id'].endswith('.fig'))


def tile(ch, o, in_top):
    p = f'{ch}.R.{o}'
    zero = EL[p + '.fig']['text'] == '$0'
    return (f'<div class="tile{" zero" if zero else ""}">' + ('<div class="mark"></div>' if in_top else '')
            + f'<div class="l1">{t(p + ".name", "b")}{t(p + ".party", "soft")}</div>'
            + f'<div class="l2">{t(p + ".fig", "fig")}{t(p + ".bill", "b")}</div></div>')


def panel(ch):
    big = biggest()
    s = f'<div class="panel" data-col="1"><div class="ph">{t(ch + ".head", "head")}{t(ch + ".share", "b")}</div>'
    s += t(ch + '.L.count', 'bh') + '<div class="list" data-block="marks">'
    for o in range(1, n_of(ch, 'L') + 1):
        p = f'{ch}.L.{o}'
        w = max(2, int(BAR_MAX * amount(p + '.fig') / big + 0.5))
        s += t(p + '.place', 'soft b') + t(p + '.name', 'b')
        s += f'<div class="barc"><div class="bar" style="width:{w}px"></div>{t(p + ".fig", "b")}</div>'
        s += (f'<div class="billc"><div class="mk"></div>{t(p + ".bill", "b")}</div>' if has(p + '.bill') else '<div></div>')
    s += '</div>' + t(ch + '.R.count', 'bh')
    s += f'<div class="grid" data-block="marks">{"".join(tile(ch, o, (ch, str(o)) in TOPS) for o in range(1, n_of(ch, "R") + 1))}</div></div>'
    return s


def square():
    s = f'<div data-zone="above">{t(HEADLINE, "head")}{t("sub", "sub")}{t("sub.clients", "sub")}'
    s += (f'<div class="key"><div class="kk"><div class="sw"></div>{t("K.filled")}</div><div class="kk"><div class="sw zero"></div>{t("K.white")}</div>'
          f'<div class="kk"><div class="mk"></div>{t("K.mark")}</div>{t("K.any", "b")}</div></div>')
    s += '<div class="marks" data-zone="marks"><div class="panels">' + panel('House') + panel('Senate') + '</div>'
    s += (f'<div class="ctl">{t("C.big", "b")}<div class="cr">'
          f'<div class="cc">{t("C.House", "b")}<div class="units" data-block="marks">{UNITS["House"]}</div>{t("C.deleg", "soft")}</div>'
          f'<div class="cc">{t("C.Senate", "b")}<div class="units" data-block="marks">{UNITS["Senate"]}</div></div></div></div></div>')
    s += (f'<div class="foot" data-zone="foot"><div class="fl">{t("F.c1", "b")}{t("F.c2", "b")}</div>'
          f'<div class="fl">{t("F.roster", "soft")}{t("F.notice", "soft")}</div>{t("F.sources", "soft")}</div>')
    return s




def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    body = square()
    doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
    (out / 'figure.html').write_text(doc)
    print(f'build: figure.html written, {len(E)} strings')
    if not a.render:
        return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(NO_BROWSER + ' (Playwright for Python is not installed)')
        sys.exit(3)
    if a.chrome and not os.access(a.chrome, os.X_OK):
        print(NO_BROWSER + f' ({a.chrome} is not there)')
        sys.exit(3)
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        kw = {'args': ['--headless=new', '--disable-crash-reporter'],
              'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
        if a.chrome:
            kw['executable_path'] = a.chrome
        try:
            b = pw.chromium.launch(**kw)
        except Exception as x:
            print(NO_BROWSER + f' ({type(x).__name__})')
            sys.exit(3)
        pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        pg.set_content(doc)
        ok = pg.evaluate("""async () => { const ws=[400,700,800];
          await Promise.all(ws.map(w=>document.fonts.load(w+' 24px I'))); await document.fonts.ready;
          return ws.every(w=>document.fonts.check(w+' 24px I')); }""")
        if not ok:
            print('build: the fonts of build/fonts/ were not applied')
            sys.exit(1)
        h = pg.evaluate('document.documentElement.scrollHeight')
        if h > PAGE:
            print(f'build: the page is {h} px tall, not {PAGE}: no picture written')
            sys.exit(1)
        pg.screenshot(path=str(out / 'figure.png'), full_page=True)
        b.close()
    print('build: figure.png written')


if __name__ == '__main__':
    main()
