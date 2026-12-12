"""Draws the card from elements.tsv: one row per member, in the order elements.tsv gives. Left of each row: the member's name, party,
state and chamber. Middle: on chips for China, a passage of the member's own words in quotation marks with its day, or the act (never in quotation
marks) with its day. Right: on data centers at home, a passage of the member's own words with its day or its source, or the act (never in
quotation marks) with its day. Writes figure.html (the page the picture is rendered from; the fonts written into it).
With --measure it opens that page in a Chrome browser through Playwright for Python and tests the layout without writing a picture:
every drawn text's font size at the 430-pixel scale (at least 6.5 pixels there, and 7.8 for a quotation or an act), no text wider than its column, no two texts' line boxes
overlapping, nothing outside the page, no line break inside a bill number, a date or "X of Y", and the page's limits (page_limits); it
writes layout.tsv (one line per text).
With --render it makes the same tests and then renders figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
--plant-break (a control) draws those places with ordinary spaces; a line then breaks inside one of them and the build must refuse.
The headline is drawn in the lines H1_BREAK_BEFORE sets (each phrase begins a line; the headline's words are not changed: the lines joined
with a space are the headline); the measure counts the words of each drawn line of the headline (written to h1_lines_a.tsv) and refuses a
line of fewer than three. Every text box stands between the left and right ends of the rules (the line under the column heads); --plant-wide (a control) draws the
two passage columns wider than the rules, and the build must refuse.
--plant-h1-unbroken (a control) draws the headline without those breaks; its last line is then one word and the
build must refuse.

One form: --form a (the only one) draws every row and writes figure.html and figure.png.
Usage: python3 -I -B build/build.py --outdir <dir> [--form a] [--measure | --render] [--chrome <path to the browser>] [--plant-break]
       [--plant-h1-unbroken] [--plant-wide]
Writes only new files in --outdir (it refuses a file that exists) and removes nothing. Exit codes: 0 done; 1 a layout test failed;
3 no browser on this host.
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
INK, MUTED, RULE, RED, TINT, PAPER = '#1b211e', '#5a625e', '#d8d2c4', '#c8321f', '#efe9dc', '#f7f4ee'
BODY_PX = 23
PAD_X = 46   # the page's left and right margin; the rules run between the margins
NW, CW, GAP = 212, 568, 30   # the name column, each of the two passage columns, the gap between columns: together the rules' width
assert NW + 2 * CW + 2 * GAP == 1500 - 2 * PAD_X
WIDE = [False]   # --plant-wide (a control): the columns 14 px wider each, past the rules
NO_BROWSER = 'no browser on this host'
MIN_AT_430 = 6.5   # every text (8.5 pixels at 560, the floor of the repository's cards)
QUOTE_AT_430 = 7.8   # a quotation or an act
SCALE = 430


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


FORM = ['a']   # the one form (figure.png)


def chosen():
    """The drawn elements: drawn 'yes'; 'no' is a candidate, never drawn."""
    E, sizes = {}, {}
    for r in tsv(FOLDER / 'elements.tsv'):
        if r['drawn'] not in ('yes', FORM[0]):
            continue
        E[r['element_id']] = r['text']
        sizes[r['element_id']] = r['size_px_on_1500']
    return E, sizes


# What no line may break inside: a bill number, a date (with or without its year), "X of Y", "X to Y", a party and state.
KEEP_SOURCE = (r'(H\.R\.|S\.)[ \u00a0]\d+|(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)[ \u00a0]'
               r'\d{1,2}(,[ \u00a0]\d{4})?|\d+[ \u00a0]of[ \u00a0](the[ \u00a0])?\d+|\d+[ \u00a0]to[ \u00a0]\d+')
KEEP_WHOLE = [True]
H1_BREAK_BEFORE = ('for restricting', 'and are also', 'at home or')   # each begins a line of the headline
H1_BREAK = [True]
H1_MIN_WORDS = 3   # no line of the headline holds fewer words


def h1_lines(rest):
    """the headline after its large number, as the lines it is drawn in (joined with a space they are the headline's text)"""
    if not H1_BREAK[0]:
        return [rest]
    for b in H1_BREAK_BEFORE:
        assert rest.count(' ' + b + ' ') == 1, f'the headline does not hold the break phrase {b!r} once'
        rest = rest.replace(' ' + b + ' ', '\n' + b + ' ', 1)
    return rest.split('\n')


def keep_whole(text):
    if not KEEP_WHOLE[0]:
        return text
    return re.sub(KEEP_SOURCE, lambda m: m.group(0).replace(' ', '\u00a0'), text)


def t(E, sizes, k, cls, extra='', tag='div'):
    if k not in E:
        return ''
    return f'<{tag} class="{cls}" style="font-size:{sizes[k]}px{extra}" data-el="{k}">{escape(keep_whole(E[k]))}</{tag}>'


def cell(E, sizes, i, side, cls):
    """A passage (or an act) with its day after it on the same line, in the muted type of the day."""
    k, d = f'r{i}.{side}', f'r{i}.{side}_day'
    day = (f' <span class="dy" style="font-size:{sizes[d]}px" data-el="{d}">{escape(keep_whole(E[d]))}</span>') if d in E else ''
    return f'<div class="{cls}" style="font-size:{sizes[k]}px" data-el="{k}">{escape(keep_whole(E[k]))}{day}</div>'


def rows_drawn(E):
    return sorted({int(k.split('.')[0][1:]) for k in E if re.fullmatch(r'r\d+\.name', k)})


def page1(E, sizes):
    cw = CW + 14 if WIDE[0] else CW
    return page1_(E, sizes, cw)


def page1_(E, sizes, CW):
    """The square: the headline with its number large once; the sentence under it; two column heads; one row a member; the foot."""
    rows = ''
    for i in rows_drawn(E):
        marked = f'r{i}.mark' in E
        cls = 'row marked' if marked else 'row'
        act = not E[f'r{i}.left'].startswith('"')
        ract = not E[f'r{i}.right'].startswith('"')
        rows += (f'<div class="{cls}" data-row="{i}">'
                 f'<div class="nc" data-col="r{i}n">{t(E, sizes, f"r{i}.name", "nm")}{t(E, sizes, f"r{i}.who", "wh")}{t(E, sizes, f"r{i}.mark", "mk")}</div>'
                 f'<div class="lc" data-col="r{i}l">{cell(E, sizes, i, "left", "act" if act else "qt")}</div>'
                 f'<div class="rc" data-col="r{i}r">{cell(E, sizes, i, "right", "act" if ract else "qt")}</div></div>')
    h1 = E['h1']
    m = re.match(r'(\d+) ', h1)
    if m:
        head = (f'<div class="h1" style="font-size:{sizes["h1"]}px" data-el="h1"><span class="big">{m.group(1)}</span>'
                + '<br>'.join(escape(keep_whole(x)) for x in h1_lines(h1[len(m.group(1)):])) + '</div>')
    else:
        head = t(E, sizes, 'h1', 'h1')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter"}}
.wrap{{width:1500px;height:1500px;padding:22px {PAD_X}px 14px;display:flex;flex-direction:column;overflow:hidden}}
.h1{{font-weight:800;line-height:1.08;letter-spacing:-0.9px}}
.h1 .big{{float:left;font-size:178px;line-height:0.80;color:{RED};letter-spacing:-6px;margin:6px 22px 0 -4px}}
.sub{{font-weight:400;color:{INK};line-height:1.22;margin-top:10px;clear:both}}
.heads{{display:grid;grid-template-columns:{NW}px {CW}px {CW}px;column-gap:{GAP}px;border-bottom:4px solid {INK};padding:0 0 5px;margin-top:12px}}
.hd{{font-weight:800;letter-spacing:1.0px;line-height:1.15;color:{RED}}}
.rows{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between;padding:2px 0 2px}}
.row{{display:grid;grid-template-columns:{NW}px {CW}px {CW}px;column-gap:{GAP}px;padding:3px 0 3px;border-bottom:2px solid {RULE}}}
.row:last-child{{border-bottom:none}}
.row.marked{{background:{TINT};padding-left:8px;margin-left:-8px}}
.nm{{font-weight:800;line-height:1.12}}
.wh{{font-weight:400;line-height:1.2;color:{MUTED};margin-top:2px}}
.mk{{font-weight:700;line-height:1.18;color:{MUTED};margin-top:4px}}
.qt{{font-weight:700;line-height:1.15;color:{INK}}}
.act{{font-weight:400;font-style:normal;line-height:1.15;color:{MUTED}}}
.dy{{font-weight:400;color:{MUTED};white-space:nowrap;padding-left:6px}}
.foot{{border-top:4px solid {INK};padding-top:6px;margin-top:2px}}
.fx{{font-weight:400;color:{MUTED};line-height:1.2}}
</style></head><body><div class="wrap" data-col="0">
<div data-col="0" data-zone="top">{head}{t(E, sizes, 'sub', 'sub')}</div>
<div class="heads" data-zone="heads"><div data-col="hn"></div><div data-col="hl">{t(E, sizes, 'head.left', 'hd')}</div><div data-col="hr">{t(E, sizes, 'head.right', 'hd')}</div></div>
<div class="rows" data-zone="marks">{rows}</div>
<div class="foot" data-col="0" data-zone="feet">{t(E, sizes, 'foot', 'fx')}</div>
</div></body></html>
"""


def page():
    E, sizes = chosen()
    return page1(E, sizes), E


LAYOUT = r"""() => {
  const out = [], bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  const els = [...document.querySelectorAll('[data-el]')];
  const whole = x => Math.trunc(x + 0.5);
  for (const e of els) {
    const r = e.getBoundingClientRect(), col = e.closest('[data-col]').getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(e).fontSize), lh = parseFloat(getComputedStyle(e).lineHeight) || fs * 1.2;
    out.push([e.dataset.el, fs, whole(r.left), whole(r.top), whole(r.width), whole(r.height), whole(col.width),
              e.scrollWidth, e.clientWidth, whole(r.height / lh)]);
    if (e.scrollWidth > e.clientWidth + 1 || r.right > col.right + 1 || r.left < col.left - 1) bad.push('wider than its column: ' + e.dataset.el);
    if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside the page: ' + e.dataset.el);
  }
  const rules = document.querySelector('.heads').getBoundingClientRect();
  for (const e of els) for (const r of e.getClientRects()) {
    if (r.right > rules.right + 0.5 || r.left < rules.left - 0.5) { bad.push('past the rules: ' + e.dataset.el + ' (' + whole(r.left) + ' to ' + whole(r.right) + '; the rules ' + whole(rules.left) + ' to ' + whole(rules.right) + ')'); break; }
  }
  const KEEP = new RegExp(KEEP_SOURCE, 'g');
  for (const e of els) {
    const node = [...e.childNodes].find(n => n.nodeType === 3);
    if (!node) continue;
    for (const m of node.textContent.matchAll(KEEP)) {
      const rg = document.createRange(); rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      const tops = new Set([...rg.getClientRects()].filter(q => q.width > 0.5).map(q => whole(q.top)));
      if (tops.size > 1) bad.push('a line breaks inside "' + m[0] + '": ' + e.dataset.el);
    }
  }
  const marks = [...document.querySelectorAll('svg[data-mark]')];
  const lineBox = (e, r) => {
    if (getComputedStyle(e).display !== 'inline') return r;
    const lh = parseFloat(getComputedStyle(e).lineHeight), pad = Math.max(0, (r.height - lh) / 2);
    return {left: r.left, right: r.right, top: r.top + pad, bottom: r.bottom - pad};
  };
  const boxes = els.flatMap(e => [...e.getClientRects()].map(r => [e.dataset.el, lineBox(e, r), e])).concat(marks.map((m, i) => ['mark' + i + ':' + m.dataset.mark, m.getBoundingClientRect(), m]));
  for (let a = 0; a < boxes.length; a++) for (let b = a + 1; b < boxes.length; b++) {
    if (boxes[a][0] === boxes[b][0]) continue;
    if (boxes[a][2].contains(boxes[b][2]) || boxes[b][2].contains(boxes[a][2])) continue;
    const x = boxes[a][1], y = boxes[b][1];
    if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) bad.push('overlap: ' + boxes[a][0] + ' and ' + boxes[b][0]);
  }
  const zones = {};
  for (const z of document.querySelectorAll('[data-zone]')) { const r = z.getBoundingClientRect(); zones[z.dataset.zone] = [whole(r.top), whole(r.height)]; }
  const h = document.querySelector('[data-el=h1]'), hl = new Map();
  if (h) for (const node of [...h.childNodes].filter(n => n.nodeType === 3)) {
    for (const m of node.textContent.matchAll(/\S+/g)) {
      const rg = document.createRange(); rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      const top = whole(rg.getClientRects()[0].top);
      if (!hl.has(top)) hl.set(top, []);
      hl.get(top).push(m[0].replace(/\u00a0/g, ' '));
    }
  }
  const h1lines = [...hl.entries()].sort((a, b) => a[0] - b[0]).map(e => e[1].join(' '));
  out.push(['__page__', 0, 0, 0, document.documentElement.scrollWidth, document.documentElement.scrollHeight, 0, 0, 0, 0]);
  const tops = new Set();
  for (const e of document.querySelectorAll('[data-zone=feet] [data-el]')) for (const r of e.getClientRects()) {
    const lh = parseFloat(getComputedStyle(e).lineHeight);
    for (let y = r.top; y < r.bottom - 2; y += lh) tops.add(whole(y / 4));
  }
  out.push(['__feetlines__', 0, 0, 0, 0, tops.size, 0, 0, 0, 0]);
  for (const [k, v] of Object.entries(zones)) out.push(['__zone__' + k, 0, 0, v[0], 0, v[1], 0, 0, 0, 0]);
  return [out, bad, h1lines];
}"""


def png_size(data_):
    if data_[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data_[16:24])


def browser(chrome):
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        print(NO_BROWSER + ' (Playwright for Python is not installed)')
        sys.exit(3)
    if chrome and not (os.path.isfile(chrome) and os.access(chrome, os.X_OK)):
        print(NO_BROWSER + f' ({chrome} is not there)')
        sys.exit(3)


def open_page(pw, html_text, chrome, home):
    kw = {'args': ['--headless=new', '--disable-crash-reporter'],
          'env': dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))}
    if chrome:
        kw['executable_path'] = chrome
    try:
        b = pw.chromium.launch(**kw)
    except Exception as x:
        print(NO_BROWSER + f' ({type(x).__name__})')
        sys.exit(3)
    pg = b.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
    pg.set_content(html_text)
    ok = pg.evaluate("""async () => { const ws=[400,700,800];
      await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Card Inter"'))); await document.fonts.ready;
      return ws.every(w=>document.fonts.check(w+' 24px "Card Inter"')); }""")
    if not ok:
        print('build: the fonts of build/fonts/ were not applied')
        sys.exit(1)
    return b, pg


LIMITS = {'h1': 4, 'sub': 3, 'head.left': 1, 'head.right': 1}
KEY_LINES, FEET_LINES, MARKS_SHARE, HEADLINE_RATIO = 0, 2, 0.60, 2.0


def page_limits(rows):
    """The page's hard limits: 1500 by 1500 exactly; the headline at most 4 lines and at least 2.0 times the body's type; the
    sentence under it at most 3 lines; each column head 1 line; no key; the foot at most 2 lines; the rows at least 60% of the page's height.
    Returns (faults, measures)."""
    bad, m = [], {}
    txt = {r[0]: r for r in rows if not r[0].startswith('__')}
    pg = next(r for r in rows if r[0] == '__page__')
    m['page'] = (pg[4], pg[5])
    if (pg[4], pg[5]) != (1500, 1500):
        bad.append(f'page is {pg[4]} by {pg[5]}, not 1500 by 1500')
    zones = {r[0][8:]: (r[3], r[5]) for r in rows if r[0].startswith('__zone__')}
    m['zones'] = zones
    for k, n in LIMITS.items():
        if k in txt and txt[k][9] > n:
            bad.append(f'{k} takes {txt[k][9]} lines, more than {n}')
    m['lines'] = {k: txt[k][9] for k in txt}
    key = sum(txt[k][9] for k in txt if k.startswith('key.'))
    fl = [r for r in rows if r[0] == '__feetlines__']
    feet = fl[0][5] if fl else sum(txt[k][9] for k in txt if k.startswith('foot'))
    m['key_lines'], m['feet_lines'] = key, feet
    if key > KEY_LINES:
        bad.append(f'the key takes {key} lines, more than {KEY_LINES}')
    if feet > FEET_LINES:
        bad.append(f'the feet take {feet} lines, more than {FEET_LINES}')
    if 'h1' in txt and txt['h1'][1] < HEADLINE_RATIO * BODY_PX:
        bad.append(f"the headline's type {txt['h1'][1]} px is under {HEADLINE_RATIO} times the body's {BODY_PX} px")
    if 'marks' in zones:
        share = zones['marks'][1] / 1500
        m['marks_share'] = share
        if share < MARKS_SHARE:
            bad.append(f'the marks take {share:.1%} of the height, under {MARKS_SHARE:.0%}')
    else:
        bad.append('no marks zone')
    return bad, m


def layout_faults(rows, bad):
    for el, fs, *_ in rows:
        if el.startswith('__'):
            continue
        if fs * SCALE / 1500 < MIN_AT_430 - 1e-9:
            bad.append(f'too small at {SCALE} pixels: {el} {fs * SCALE / 1500:.2f} px')
        if re.fullmatch(r'r\d+\.(left|right)', el) and fs * SCALE / 1500 < QUOTE_AT_430 - 1e-9:
            bad.append(f'a quotation too small at {SCALE} pixels: {el} {fs * SCALE / 1500:.2f} px')
    if any(r[0] == '__page__' for r in rows):
        bad += page_limits(rows)[0]
    return bad


def h1_faults(lines, h1):
    """the drawn lines of the headline (its words, by the top of each word; the large number is drawn apart): each holds at least
    H1_MIN_WORDS words, and joined with a space they are the headline after its number"""
    bad = [f'a line of the headline holds {len(x.split())} word(s), fewer than {H1_MIN_WORDS}: {x!r}' for x in lines if len(x.split()) < H1_MIN_WORDS]
    m = re.match(r'(\d+) ', h1)
    if ' '.join(lines) != (h1[len(m.group(1)) + 1:] if m else h1):
        bad.append('the drawn lines of the headline are not the headline')
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome')
    ap.add_argument('--plant-break', action='store_true')
    ap.add_argument('--plant-h1-unbroken', action='store_true')
    ap.add_argument('--plant-wide', action='store_true')
    ap.add_argument('--form', choices=['a'], default='a')
    a = ap.parse_args()
    FORM[0] = a.form
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    stem = 'figure'
    made = [out / f'{stem}.html'] + ([out / f'layout_{a.form}.tsv', out / f'h1_lines_{a.form}.tsv'] if a.measure or a.render else []) + ([out / f'{stem}.png'] if a.render else [])
    for p in made:
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    if a.measure or a.render:
        browser(a.chrome)
    KEEP_WHOLE[0] = not a.plant_break
    H1_BREAK[0] = not a.plant_h1_unbroken
    WIDE[0] = a.plant_wide
    doc, E = page()
    (out / f'{stem}.html').write_text(doc)
    line = f'build: form {a.form}: wrote {stem}.html ({len(E)} texts)'
    if not (a.measure or a.render):
        print(line)
        return
    from playwright.sync_api import sync_playwright
    home = out / f'browser_home_{a.form}'
    home.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b, pg = open_page(pw, doc, a.chrome, home)
        version = b.version
        rows, bad, h1l = pg.evaluate(LAYOUT.replace('KEEP_SOURCE', repr(KEEP_SOURCE)))
        bad = layout_faults(rows, bad)
        bad += h1_faults(h1l, E['h1'])
        png = pg.screenshot(animations='disabled') if (a.render and not bad) else None
        b.close()
    with open(out / f'layout_{a.form}.tsv', 'x') as f:
        f.write('element\tfont_px_on_1500\tfont_px_at_430\tleft\ttop\twidth\theight\tcolumn_width\tscroll_width\tclient_width\tlines\n')
        for r in rows:
            if not r[0].startswith('__'):
                f.write('\t'.join(str(x) for x in [r[0], r[1], f'{r[1] * SCALE / 1500:.2f}'] + r[2:]) + '\n')
    with open(out / f'h1_lines_{a.form}.tsv', 'x') as f:
        f.write('line\twords\ttext\n' + ''.join(f'{i}\t{len(x.split())}\t{x}\n' for i, x in enumerate(h1l, 1)))
    small = min(r[1] * SCALE / 1500 for r in rows if not r[0].startswith('__'))
    line += f'; browser {version}; layout: {len(rows)} texts measured, smallest at {SCALE} px {small:.2f} px, {len(bad)} faults'
    if bad:
        print(line)
        for x in bad:
            print('  LAYOUT', x)
        print('build: FAIL')
        sys.exit(1)
    if png is not None:
        w, h = png_size(png)
        if (w, h) != (3000, 3000):
            print(f'build: picture is {w}x{h}, not 3000x3000')
            sys.exit(1)
        with open(out / f'{stem}.png', 'xb') as f:
            f.write(png)
        line += f'; picture {w}x{h}'
    print(line)
    print('build: PASS')


if __name__ == '__main__':
    main()
