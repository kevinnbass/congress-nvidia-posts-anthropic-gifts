"""Draws the card of the SAFE AI Act discussion draft, in its own words, with its three authors, from elements.tsv (every text of the
card, as drawn). Writes figure.html (the page the picture is rendered from; the fonts are written into it) and layout.tsv (every text:
size, place, lines), then opens the page in Google Chrome through Playwright for Python and tests it; with --render it also writes
figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2).
Tests, in the browser: every text set at a font size of at least 8.5 pixels when the picture is shown 560 pixels wide; each text at the size elements.tsv
gives it; no text outside the page's margin; no two texts' lines overlapping; the title at most 3 lines and the feet at most 4 lines in
all; no text of several lines in the wide columns ending in a line under 160 page pixels wide (the row labels' column of 200 pixels is left out); no break inside a kept run (a dollar amount, a date, a place such as "30th", a count such as "149 of the 431", a section number, a
span of days or months, the exponent, the repository's address); the two rows at least 60% of the page's height; each text read back
from the page equal to elements.tsv; no raised or lowered numeral; the page does not scroll; no drawn line of any text begins or ends
on a separator (" · "). An author's tile with a place is drawn on two lines, the name, party and amount on the first and the place on
the second; the separator between amount and place stands in the page's text (elements.tsv's string is read back whole)
but is not drawn at that line break (style rule place_line).
Usage: python3 -I -B build/build.py --outdir <new folder> [--render] [--chrome <path>] [--elements <elements.tsv>] [--style-off <name>]
--measure (the default) makes the same tests and writes no picture. --style-off takes one named style rule out and --plant-css adds
one style rule (controls: a test must then fail). Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no Playwright or no browser."""
import argparse
import os
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGE = 1500
MARGIN = 22
MIN_AT_560 = 8.5
SHORT_LINE = 160  # page pixels: the last line of a text of several lines is at least this wide (no word left alone on a line)
PAPER, INK, MUTED, RED, TINT = '#f6f3ec', '#1c1d1b', '#4f524a', '#c8102e', '#f6dede'

STYLE = {
    'nobreak': '.nb{white-space:nowrap}',
    'rows_fill': '.row.r2{flex:1 1 auto}',
    'quote_gap': '.q + .q{margin-top:18px}',
    'rank_whole': '.rk{white-space:nowrap}',
    'place_line': '.au .rk{display:block} .au .sep{display:none}',
}

NOBREAK = re.compile(r'\$[0-9][0-9,.]*|(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}(?:, [0-9]{4})?'
                     r'|[0-9]+ of (?:the )?[0-9]+|[0-9]+(?:st|nd|rd|th)\b|SEC\. [0-9]+\([a-z]\)(?:\([0-9]+\))?|Sec\. [0-9]+'
                     r'|[0-9]+ days|[0-9]+-month|10\^26|[DR]-[A-Z]{2}|github\.com/[^\s,]+')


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


def txt(s):
    """Escapes a string and wraps every kept run in one unbreakable span."""
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


def page(E, S, style_off, plant_css=''):
    def t(k, cls):
        return f'<div class="t {cls}" data-el="{k}" style="font-size:{S[k]}px">{txt(E[k])}</div>'

    def author(k):
        parts = E[k].split(' · ')
        amt = f'<span class="amt">{txt(parts[1])}</span>'
        rest = f'<span class="sep"> · </span><span class="rk">{txt(" · ".join(parts[2:]))}</span>' if len(parts) > 2 else ''
        return f'<div class="t au" data-el="{k}" style="font-size:{S[k]}px"><span class="nm">{txt(parts[0])}</span> · {amt}{rest}</div>'
    quotes = ''.join(f'<div class="q">{t(q + ".sec", "sec")}{t(q, "qw")}</div>' for q in ('q1', 'q2', 'q3', 'q4'))
    style = '\n'.join(v for n, v in STYLE.items() if n != style_off) + (('\n' + plant_css) if plant_css else '')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{PAGE}px;height:{PAGE}px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:{PAGE}px;height:{PAGE}px;padding:{MARGIN}px 26px;display:flex;flex-direction:column}}
.t{{line-height:1.25}}
.kicker{{font-weight:700;color:{RED};letter-spacing:.3px}}
.title{{font-weight:800;line-height:1.12;letter-spacing:-.8px;margin-top:8px}}
.rows{{display:flex;flex-direction:column;flex:1 1 auto;margin-top:14px}}
.row{{display:grid;grid-template-columns:200px 1fr;column-gap:20px;border-top:4px solid {INK};padding:12px 0}}
.row.r1 .body{{background:{TINT};padding:10px 14px 12px}}
.rh{{font-weight:800;color:{RED}}}
.lab{{font-weight:700;color:{MUTED}}}
.au{{font-weight:700;margin-top:6px}}
.amt{{color:{RED};font-weight:800;font-size:1.12em}}
.base{{font-weight:700;margin-top:10px}}
.q{{margin-top:6px}}
.sec{{font-weight:800;color:{RED};letter-spacing:.3px}}
.qw{{font-weight:700;letter-spacing:-.2px;border-left:6px solid {RED};padding-left:12px;margin-top:3px}}
.cover{{color:{MUTED};margin-top:22px}}
.foot{{border-top:3px solid {INK};padding-top:8px}}
.ft{{color:{MUTED}}} .ft.b{{color:{INK};font-weight:700}}
{style}
</style></head><body><div class="wrap">
{t('kicker', 'kicker')}{t('title', 'title')}
<div class="rows">
<div class="row r1">{t('r1.head', 'rh')}<div class="body">{t('r1.label', 'lab')}{author('r1.beyer')}{author('r1.maloy')}{author('r1.jacobs')}{t('r1.base', 'base')}</div></div>
<div class="row r2">{t('r2.head', 'rh')}<div class="body">{quotes}{t('r2.cover', 'cover')}</div></div>
</div>
<div class="foot">{t('foot.why', 'ft b')}{t('foot.made', 'ft')}{t('foot.src', 'ft')}</div>
</div></body></html>"""


MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], amt: [], rows: null, sup: document.querySelectorAll('sup,sub').length,
               page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const frs = [...r.getClientRects()].filter(q => q.width > 0.5 && q.height > 0.5);
    const lines = {};
    for (const q of frs) { const k = Math.round(q.top + q.height / 2); let hit = null;
      for (const key of Object.keys(lines)) if (Math.abs(key - k) < q.height * 0.4) hit = key;
      const key = hit === null ? k : hit; const L = lines[key] || {x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9};
      L.x0 = Math.min(L.x0, q.left); L.x1 = Math.max(L.x1, q.right); L.y0 = Math.min(L.y0, q.top); L.y1 = Math.max(L.y1, q.bottom); lines[key] = L; }
    const b = el.getBoundingClientRect();
    const drawn = []; const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) for (let i = 0; i < n.data.length; i++) {
      const cr = document.createRange(); cr.setStart(n, i); cr.setEnd(n, i + 1);
      const q = [...cr.getClientRects()].filter(z => z.width > 0.01 || z.height > 0.5)[0];
      if (q) drawn.push([q.top + q.height / 2, q.height, n.data[i]]); }
    const dl = [];
    for (const [mid, hh, ch] of drawn) { const last = dl[dl.length - 1];
      if (last && Math.abs(last.mid - mid) < hh * 0.4) last.s += ch; else dl.push({mid: mid, s: ch}); }
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), x: b.left, y: b.top, w: b.width, h: b.height,
                    lines: Object.values(lines).sort((a, c) => a.y0 - c.y0), text: el.textContent, drawn_lines: dl.map(z => z.s)});
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el, parts: rs.length});
  }
  for (const s of document.querySelectorAll('.amt')) out.amt.push([s.textContent, parseFloat(getComputedStyle(s).fontSize)]);
  const rw = document.querySelector('.rows'); if (rw) { const q = rw.getBoundingClientRect(); out.rows = [q.top, q.bottom]; }
  return out;
}"""


def faults_of(m, E, S):
    F = []
    floor = MIN_AT_560 * PAGE / 560
    seen = set()
    for t in m['texts']:
        seen.add(t['el'])
        if t['fs'] + 1e-6 < floor:
            F.append(f'size {t["el"]} {t["fs"]}px on the {PAGE} page = {t["fs"] * 560 / PAGE:.2f} px at 560')
        if abs(t['fs'] - float(S[t['el']])) > 0.01:
            F.append(f'size {t["el"]} drawn {t["fs"]}, elements.tsv {S[t["el"]]}')
        if t['text'] != E[t['el']]:
            F.append(f'read back {t["el"]}: {t["text"]!r} is not elements.tsv {E[t["el"]]!r}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > PAGE - MARGIN + 0.5 or L['y0'] < MARGIN - 6 or L['y1'] > PAGE - MARGIN + 6:
                F.append(f'outside {t["el"]} {L}')
    for k in E:
        if k not in seen:
            F.append(f'not drawn: {k}')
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
    for t in m['texts']:
        if t['el'] == 'title' and len(t['lines']) > 3:
            F.append(f'lines title: {len(t["lines"])} > 3')
    for t in m['texts']:
        if t['w'] > 400 and len(t['lines']) > 1 and t['lines'][-1]['x1'] - t['lines'][-1]['x0'] < SHORT_LINE:
            F.append(f'short last line {t["el"]}: {t["lines"][-1]["x1"] - t["lines"][-1]["x0"]:.0f} page px < {SHORT_LINE}')
    for t in m['texts']:
        for i, ln in enumerate(t['drawn_lines'], 1):
            if ln.strip().startswith('·') or ln.strip().endswith('·'):
                F.append(f'separator at a line edge {t["el"]} line {i}: {ln.strip()!r}')
    fl = sum(len(t['lines']) for t in m['texts'] if t['el'].startswith('foot.'))
    if fl > 4:
        F.append(f'foot lines {fl} > 4')
    for s in m['nb']:
        if s['parts'] != 1:
            F.append(f'break inside "{s["text"]}" ({s["el"]})')
    share = (m['rows'][1] - m['rows'][0]) / PAGE
    if share < 0.6:
        F.append(f'rows {share:.3f} of the height < 0.6')
    if m['sup']:
        F.append(f'{m["sup"]} raised or lowered numerals')
    if m['page'] != [PAGE, PAGE]:
        F.append(f'page scrolls to {m["page"]}')
    return F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--elements', default=str(ROOT / 'elements.tsv'))
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--style-off', default='')
    ap.add_argument('--plant-css', default='')
    a = ap.parse_args()
    rows = [r for r in tsv(a.elements) if r['drawn'] == 'yes']
    E = {r['element_id']: r['text'] for r in rows}
    S = {r['element_id']: r['size_px_on_1500'] for r in rows}
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build.py: {out / n} exists')
    (out / 'figure.html').write_text(page(E, S, a.style_off, a.plant_css), encoding='utf-8')
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build.py: Playwright for Python is not installed')
        sys.exit(3)
    if not Path(a.chrome).exists():
        print(f'build.py: no browser at {a.chrome}')
        sys.exit(3)
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    env = dict(os.environ, HOME=str(home.resolve()))
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=a.chrome, env=env, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        version = b.version
        p = b.new_page(viewport={'width': PAGE, 'height': PAGE}, device_scale_factor=2)
        p.goto((out / 'figure.html').resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => true)')
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, E, S)
        lay = ['element\tfont_px_on_1500\tpx_at_560\tlines\tx\ty\tw\th']
        for t in m['texts']:
            lay.append(f'{t["el"]}\t{t["fs"]:g}\t{t["fs"] * 560 / PAGE:.2f}\t{len(t["lines"])}\t{t["x"]:.1f}\t{t["y"]:.1f}\t{t["w"]:.1f}\t{t["h"]:.1f}')
        (out / 'layout.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if a.render and not F:
            p.screenshot(path=str(out / 'figure.png'), full_page=False)
        b.close()
    share = (m['rows'][1] - m['rows'][0]) / PAGE
    mn = min(t['fs'] for t in m['texts']) * 560 / PAGE
    tl = next(len(t['lines']) for t in m['texts'] if t['el'] == 'title')
    fl = sum(len(t['lines']) for t in m['texts'] if t['el'].startswith('foot.'))
    for f in F:
        print('FAULT', f)
    print(f'build: wrote figure.html ({len(E)} texts); browser {version}; {len(m["texts"])} texts measured, title {tl} lines, feet {fl} lines, '
          f'smallest read at 560 px {mn:.2f} px, {len(m["nb"])} runs kept on one line, rows {share:.3f} of the height, {len(F)} faults'
          f'{"; figure.png 3000 by 3000" if a.render and not F else ""}')
    print(f'build: {"PASS" if not F else "FAIL"}')
    sys.exit(0 if not F else 1)


if __name__ == '__main__':
    main()
