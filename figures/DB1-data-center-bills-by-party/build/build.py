"""Draws the card from elements.tsv and record.tsv: figure.html (the fonts written into it), then opens it in Chrome through Playwright
for Python and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) and
layout.tsv (every text: size, place, lines).
The card: the three parties as columns (Democrats, Independents, Republicans); for each class of bill drawn (record.tsv card.rows), one
row: in each party's column the count on that class of bill and the party's members in Congress in one string of one size ("21 of 259"),
the share in percent for the two large parties, and a bar as long as that share; then the bills of the class, by number, day introduced
and title. Under the first row, the Democrats on none of its bills, and the line on its one Republican and that member's bill.
Tests: every text at least 22 px on the 1500 page; no text outside the margin; no two texts overlapping; the title at most 2 lines;
no break inside a run of the pattern NOBREAK; every drawn text read back from the page equal to its row of elements.tsv; every count
drawn in one string with its party's members in Congress, every part of it in the same type; the one red text is the element whose emphasis cell names a record row,
and that row is the largest party count of its class; each bar as long as its share of the record's counts; no empty band over 90 px.
--plant <name> plants a fault, each for its own test, which must then fail: small (size), margin, overlap, title_long (the title's
lines), nobreak, text (read-back), red (a count red without its emphasis row), bar (a bar off its share), band (an empty band),
nobase (a party's count drawn without its base), base_small (the base drawn in smaller type than its count).
Usage: python3 -I -B build/build.py --outdir <new folder> [--render | --html-only] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = 1500
MARGIN = 22
MIN_PX = 22
MAX_BAND = 90
PAPER, INK, MUTED, RULE, TRACK = '#f6f3ec', '#1c1d1b', '#55584f', '#cfcabd', '#e2ded3'
RED = '#c8102e'
PARTIES = ['D', 'I', 'R']


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


NOBREAK = re.compile(r'[0-9]+ of (?:the )?[0-9]+|(?:H\.R\.|S\.|H\.Res\.) [0-9]+|(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) [0-9]{1,2}, [0-9]{4}'
                     r'|[0-9]+ members|[0-9]+ bills|the [0-9]+ [A-Z][a-z]+')


def txt(s):
    """Escapes a string and wraps every bill number, date and count in one unbreakable span."""
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], bars: [], blocks: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const frs = [...r.getClientRects()].filter(q => q.width > 0.5 && q.height > 0.5);
    const lines = {};
    for (const q of frs) { const k = Math.round(q.top + q.height / 2); let hit = null;
      for (const key of Object.keys(lines)) if (Math.abs(key - k) < q.height * 0.4) hit = key;
      const key = hit === null ? k : hit; const L = lines[key] || {x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9};
      L.x0 = Math.min(L.x0, q.left); L.x1 = Math.max(L.x1, q.right); L.y0 = Math.min(L.y0, q.top); L.y1 = Math.max(L.y1, q.bottom); lines[key] = L; }
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    const tile = el.closest('[data-tile]');
    const inner = [...el.querySelectorAll('span')].map(q => parseFloat(getComputedStyle(q).fontSize));
    out.texts.push({el: el.dataset.el, fs: parseFloat(cs.fontSize), color: cs.color, x: b.left, y: b.top, w: b.width, h: b.height,
                    tile: tile ? tile.dataset.tile : '', inner: inner, lines: Object.values(lines).sort((a, c) => a.y0 - c.y0), text: el.textContent});
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5).sort((a, c) => a.top - c.top);
    let parts = 0, low = -1e9;
    for (const q of rs) { if (q.top >= low - 1) { parts += 1; } low = Math.max(low, q.bottom); }
    out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el, parts: parts});
  }
  for (const b of document.querySelectorAll('[data-bar]')) {
    const q = b.getBoundingClientRect(); const t = b.parentElement.getBoundingClientRect();
    out.bars.push({id: b.dataset.bar, w: q.width, track: t.width});
  }
  for (const e of document.querySelectorAll('.blk')) { const q = e.getBoundingClientRect(); out.blocks.push([q.top, q.bottom]); }
  return out;
}"""

RED_RGB = 'rgb(200, 16, 46)'


def faults_of(m, E, R):
    F = []
    for t in m['texts']:
        if t['fs'] + 1e-6 < MIN_PX:
            F.append(f'size {t["el"]} {t["fs"]}px on the {PAGE} page')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > PAGE - MARGIN + 0.5 or L['y0'] < MARGIN - 6 or L['y1'] > PAGE - MARGIN + 6:
                F.append(f'outside {t["el"]}')
    allL = [(t['el'], L) for t in m['texts'] for L in t['lines']]
    for i in range(len(allL)):
        for j in range(i + 1, len(allL)):
            a, A = allL[i]
            b, B = allL[j]
            if a == b:
                continue
            ox = min(A['x1'], B['x1']) - max(A['x0'], B['x0'])
            oy = min(A['y1'], B['y1']) - max(A['y0'], B['y0'])
            if ox > 1 and oy > 1:
                F.append(f'overlap {a} / {b}')
    fs = {t['el']: t for t in m['texts']}
    if 'title' in fs and len(fs['title']['lines']) > 2:
        F.append(f'lines title: {len(fs["title"]["lines"])} > 2')
    for k, t in fs.items():
        mm = re.fullmatch(r'(\w+)\.([DIR])\.n', k)
        if not mm:
            continue
        if not re.fullmatch(r'[0-9]+ of [0-9]+', t['text']):
            F.append(f'base {k}: the count is not drawn in one string with its party\'s members in Congress')
        if any(abs(x - t['fs']) > 0.01 for x in t['inner']):
            F.append(f'base size {k}: a part of the string is drawn in other type than the count')
    reds = sorted(k for k, t in fs.items() if t['color'] == RED_RGB)
    emph = sorted(e['element_id'] for e in E if e['emphasis'] != '-')
    if reds != emph:
        F.append(f'red: drawn red {reds}, elements.tsv emphasis rows {emph}')
    for e in E:
        if e['emphasis'] == '-':
            continue
        cls = e['emphasis'].split('.')[0]
        if e['emphasis'] not in R or int(R[e['emphasis']]) != max(int(R[f'{cls}.{p}']) for p in PARTIES):
            F.append(f'red {e["element_id"]}: its emphasis row {e["emphasis"]} is not the largest party count of its class')
    for s in m['nb']:
        if s['parts'] != 1:
            F.append(f'break inside "{s["text"]}" ({s["el"]})')
    for q in m['bars']:
        cls, p = q['id'].split('.')
        share = int(R[f'{cls}.{p}']) / int(R[f'base.{p}'])
        if abs(q['w'] - share * q['track']) > 0.6:
            F.append(f'bar {q["id"]}: {q["w"]:.1f} px, its share {share:.4f} of {q["track"]:.1f} px')
    bl = sorted(m['blocks'])
    for (a0, a1), (b0, b1) in zip(bl, bl[1:]):
        if b0 - a1 > MAX_BAND:
            F.append(f'empty band of {b0 - a1:.0f} px between blocks')
    if bl and PAGE - MARGIN - bl[-1][1] > MAX_BAND:
        F.append(f'empty band of {PAGE - MARGIN - bl[-1][1]:.0f} px at the foot')
    if m['page'] != [PAGE, PAGE]:
        F.append(f'page scrolls to {m["page"]}')
    return F


def browser(chrome):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build.py: Playwright for Python is not installed')
        sys.exit(3)
    if not Path(chrome).exists():
        print(f'build.py: no browser at {chrome}')
        sys.exit(3)
    return sync_playwright, chrome


def open_page(pw, chrome, html_path):
    b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
    p = b.new_page(viewport={'width': PAGE, 'height': PAGE}, device_scale_factor=2)
    p.goto(Path(html_path).resolve().as_uri())
    p.evaluate('document.fonts.ready.then(() => true)')
    return b, p


def page(E, R, plant):
    S = {e['element_id']: e for e in E}

    def t(k, cls, inner=None):
        st = f' style="font-size:{S[k]["font_px_on_1500"]}px"'
        red = ' red' if S[k]['emphasis'] != '-' else ''
        if plant == 'red' and k == 'pause.R.n':
            red = ' red'
        return f'<div class="t {cls}{red}" data-el="{k}"{st}>{inner if inner is not None else txt(S[k]["text"])}</div>'

    def count(k):
        """a count and its base in one string: the count and the base each in a span of the same size"""
        text = S[k]['text']
        if plant == 'nobase' and k == 'pause.D.n':
            text = text.split(' of ')[0]
        if ' of ' not in text:
            return t(k, 'n', f'<span class="nb"><span class="cnt">{escape(text)}</span></span>')
        n, b = text.split(' of ', 1)
        return t(k, 'n', f'<span class="nb"><span class="cnt">{escape(n)}</span> <span class="bs">of {escape(b)}</span></span>')
    classes = ['pause', 'bars', 'protects'][:int(R['card.rows'])]
    rows = []
    for c in classes:
        tiles = []
        for p in ['D', 'I', 'R']:
            share = int(R[f'{c}.{p}']) / int(R[f'base.{p}'])
            drawn = share * 0.8 if (plant == 'bar' and c == 'pause' and p == 'D') else share
            pc = t(f'{c}.{p}.pct', 'pct') if f'{c}.{p}.pct' in S else ''
            tiles.append(f'<div class="tile" data-tile="{c}.{p}">{count(f"{c}.{p}.n")}<div class="under">{pc}'
                         f'<div class="track"><div class="bar" data-bar="{c}.{p}" style="width:{drawn * 100:.4f}%"></div></div></div></div>')
        extra_lines = ''
        if c == 'pause':
            extra_lines = f'<div class="notes">{t("pause.neither", "neither")}{t("pause.small", "post")}</div>'
        bl = ''.join(t(f'bills.{c}.{j}', 'bill') for j in range(1, int(R[f'{c}.bills']) + 1))
        rows.append(f'<div class="row blk r-{c}">{t(c + ".head", "head")}<div class="tiles">{"".join(tiles)}</div>{extra_lines}'
                    f'<div class="bills">{bl}</div></div>')
    heads = ''.join(t(f'party.{p}', 'party') for p in ['D', 'I', 'R'])
    extra = {'small': '[data-el="foot.src"]{font-size:18px !important}', 'overlap': '[data-el="pause.head"]{margin-top:-60px}',
             'title_long': '.title{font-size:150px !important}', 'margin': '.kicker{margin-left:-60px}',
             'band': '.wrap{justify-content:flex-start} .foot{margin-top:auto} .r-bars .bills{display:none}', 'base_small': '.bs{font-size:55%}'}.get(plant, '')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:28px 40px;display:flex;flex-direction:column;justify-content:space-between}}
.t{{line-height:1.18}}
.red{{color:{RED} !important}}
.kicker{{font-weight:700;color:{MUTED};letter-spacing:.6px}}
.title{{font-weight:800;line-height:1.1;letter-spacing:-1px;margin-top:4px}}
.cols,.tiles{{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:40px}}
.cols{{border-bottom:4px solid {INK};padding-bottom:4px}}
.party{{font-weight:800}}
.head{{font-weight:800}}
.tiles{{margin-top:2px}}
.n{{font-weight:800;line-height:1.2;letter-spacing:-1.5px;white-space:nowrap}}
.under{{display:flex;align-items:center;gap:14px;margin-top:4px}}
.pct{{font-weight:800;color:{MUTED};flex:0 0 auto}}
.track{{flex:1 1 auto;height:16px;background:{TRACK}}}
.r-pause .track{{height:22px}}
.bar{{height:100%;background:{INK}}}
.notes{{margin-top:8px}}
.neither{{font-weight:800}}
.post{{color:{MUTED};margin-top:2px}}
.bills{{columns:2;column-gap:36px;margin-top:6px}}
.bill{{padding-left:22px;text-indent:-22px;break-inside:avoid}}
.row+.row{{border-top:3px solid {INK};padding-top:8px}}
.foot{{border-top:3px solid {INK};padding-top:6px}}
.ft{{color:{MUTED}}}
.nb{{white-space:nowrap}}
{extra}
</style></head><body><div class="wrap">
<div class="blk">{t('kicker', 'kicker')}{t('title', 'title')}</div>
<div class="cols blk">{heads}</div>
{''.join(rows)}
<div class="foot blk">{t('foot.rule', 'ft')}{t('foot.read', 'ft')}{t('foot.src', 'ft')}</div>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--html-only', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    ap.add_argument('--elements', default=str(HERE.parent / 'elements.tsv'))
    ap.add_argument('--record', default=str(HERE.parent / 'record.tsv'))
    a = ap.parse_args()
    E = [e for e in tsv(a.elements) if e['drawn'] == 'yes']
    R = {r['id']: r['value'] for r in tsv(a.record)}
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build.py: {out / n} exists')
    want = {e['element_id']: e['text'] for e in E}
    (out / 'figure.html').write_text(page(E, R, a.plant), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure.html ({len(want)} texts); no browser opened')
        return
    spw, chrome = browser(a.chrome)
    with spw() as pw:
        b, p = open_page(pw, chrome, out / 'figure.html')
        if a.plant == 'text':
            p.evaluate("() => { const e = document.querySelector('[data-el=\\'pause.D.n\\']'); e.textContent = '18'; }")
        if a.plant == 'nobreak':
            p.evaluate("() => { const s = document.querySelector('.nb'); const t = s.textContent; s.textContent = ''; s.append(t.slice(0, 3), document.createElement('br'), t.slice(3)); }")
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, E, R)
        got = {}
        for x in m['texts']:
            got.setdefault(x['el'], x['text'])
        for k, v in want.items():
            if got.get(k) != v:
                F.append(f'read-back {k}: the page does not print its row of elements.tsv')
        for k in got:
            if k not in want:
                F.append(f'read-back {k}: drawn but not a drawn row of elements.tsv')
        lay = ['element\tfont_px_on_1500\tlines\tx\ty\tw\th']
        for x in m['texts']:
            lay.append(f'{x["el"]}\t{x["fs"]}\t{len(x["lines"])}\t{x["x"]:.1f}\t{x["y"]:.1f}\t{x["w"]:.1f}\t{x["h"]:.1f}')
        (out / 'layout.tsv').write_text('\n'.join(lay) + '\n')
        if a.render and not F:
            p.screenshot(path=str(out / 'figure.png'), full_page=False)
        b.close()
    mn = min(x['fs'] for x in m['texts'])
    bl = sorted(m['blocks'])
    gap = max([b0 - a1 for (a0, a1), (b0, b1) in zip(bl, bl[1:])] + [PAGE - MARGIN - bl[-1][1]])
    for f in F:
        print('FAULT', f)
    if F:
        print(f'build: FAIL ({len(F)} faults)')
        sys.exit(1)
    print(f'build: PASS ({len(m["texts"])} texts read back equal to elements.tsv, {len(m["bars"])} bars at their shares, every count '
          f'in one string and one size with its base, red only on its emphasis row, {len(m["nb"])} unbreakable spans; smallest {mn:.0f} px on the 1500 page; widest '
          f'empty band {gap:.0f} px{"; figure.png written" if a.render else ""})')


if __name__ == '__main__':
    main()
