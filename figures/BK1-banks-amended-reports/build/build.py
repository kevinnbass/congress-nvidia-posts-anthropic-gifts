"""Draws the Banks card from elements.tsv: figure.html (the fonts written into it), then opens it in Chrome through Playwright for Python
and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) and layout.tsv
(every text: size, place, lines). Tests: every text at least 8.5 px when the picture is shown 560 pixels wide; no text outside the page's
margin; no two texts overlapping; the title at most 3 lines; the foot at most 6 lines; no break inside a run of the pattern NOBREAK;
every drawn text read back from the page equal to its row of elements.tsv. --measure makes the tests and writes no picture.
--plant <name> plants a fault, each for its own test, which must then fail: foot_small (size), margin, overlap, title_long (the title's
lines), foot_long (the foot's lines), nobreak (a break inside a run of NOBREAK), text (read-back).
--html-only writes figure.html and opens no browser.
Usage: python3 -I -B build/build.py --outdir <new folder> [--render | --measure | --html-only] [--chrome <path>] [--plant <name>]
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
MIN_AT_560 = 8.5
PAPER, INK, MUTED = '#f6f3ec', '#1c1d1b', '#4f524a'
RED, TINT = '#c8102e', '#f6dede'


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


NOBREAK = re.compile(r'\$[0-9][0-9,.]*(?: million)?|(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}'
                     r'|[0-9]+ of (?:the )?[0-9]+|[0-9]{4}-[0-9]{4}|[0-9]{4} to [0-9]{4}|[0-9]+ (?:grants?|rows?)|github\.com/[^\s,]+|figures/[a-z-]+')


def txt(s):
    """Escapes a string and wraps every dollar amount, date, span of years, count and address in one unbreakable span."""
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


MEASURE_JS = r"""() => {
  const out = {texts: [], bars: [], nb: [], rows: null, page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const frs = [...r.getClientRects()].filter(q => q.width > 0.5 && q.height > 0.5);
    const lines = {};
    for (const q of frs) { const k = Math.round(q.top + q.height / 2); let hit = null;
      for (const key of Object.keys(lines)) if (Math.abs(key - k) < q.height * 0.4) hit = key;
      const key = hit === null ? k : hit; const L = lines[key] || {x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9};
      L.x0 = Math.min(L.x0, q.left); L.x1 = Math.max(L.x1, q.right); L.y0 = Math.min(L.y0, q.top); L.y1 = Math.max(L.y1, q.bottom); lines[key] = L; }
    const b = el.getBoundingClientRect();
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), x: b.left, y: b.top, w: b.width, h: b.height,
                    lines: Object.values(lines).sort((a, c) => a.y0 - c.y0), text: el.textContent});
  }
  for (const s of document.querySelectorAll('.nb')) {
    const rs = [...s.getClientRects()].filter(q => q.width > 0.5);
    out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el, parts: rs.length});
  }
  for (const b of document.querySelectorAll('[data-bar]')) {
    const q = b.getBoundingClientRect();
    out.bars.push({id: b.dataset.bar, sum: parseInt(b.dataset.sum), w: q.width, x: q.left, y: q.top, h: q.height});
  }
  const rw = document.querySelector('.rows'); if (rw) { const q = rw.getBoundingClientRect(); out.rows = [q.top, q.bottom]; }
  return out;
}"""

WIRE_JS = r"""(color) => {
  const boxes = [];
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    for (const q of r.getClientRects()) if (q.width > 0.5 && q.height > 0.5) boxes.push([q.left, q.top, q.width, q.height]);
  }
  for (const b of document.querySelectorAll('[data-bar]')) { const q = b.getBoundingClientRect(); b.style.background = '#9a9a9a'; }
  document.querySelectorAll('[data-el]').forEach(e => { e.style.color = 'transparent'; e.style.borderLeftColor = '#9a9a9a'; });
  document.querySelectorAll('.sw').forEach(e => e.style.background = '#9a9a9a');
  for (const [x, y, w, h] of boxes) { const d = document.createElement('div');
    d.style.cssText = `position:absolute;left:${x}px;top:${y + h * 0.18}px;width:${w}px;height:${h * 0.64}px;background:${color};z-index:9`;
    document.body.appendChild(d); }
  return boxes.length;
}"""


def faults_of(m, limits):
    """The layout tests. limits: {'title': 3, 'subhead': 3, 'foot_lines': 4, 'foot_prefix': 'foot.', 'marks': 0.6} ."""
    F = []
    floor = MIN_AT_560 * PAGE / 560
    for t in m['texts']:
        if t['fs'] + 1e-6 < floor:
            F.append(f'size {t["el"]} {t["fs"]}px on the {PAGE} page = {t["fs"] * 560 / PAGE:.2f} px at 560')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > PAGE - MARGIN + 0.5 or L['y0'] < MARGIN - 6 or L['y1'] > PAGE - MARGIN + 6:
                F.append(f'outside {t["el"]} {L}')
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
    for k, n in limits.get('max_lines', {}).items():
        for t in m['texts']:
            if t['el'] == k and len(t['lines']) > n:
                F.append(f'lines {k}: {len(t["lines"])} > {n}')
    fp = limits.get('foot_prefix')
    if fp:
        fl = sum(len(t['lines']) for t in m['texts'] if t['el'].startswith(fp))
        if fl > limits['foot_lines']:
            F.append(f'foot lines {fl} > {limits["foot_lines"]}')
    for s in m['nb']:
        if s['parts'] != 1:
            F.append(f'break inside "{s["text"]}" ({s["el"]})')
    if m.get('rows') and limits.get('marks'):
        share = (m['rows'][1] - m['rows'][0]) / PAGE
        if share < limits['marks']:
            F.append(f'marks {share:.3f} of the height < {limits["marks"]}')
    if m['page'] != [PAGE, PAGE]:
        F.append(f'page scrolls to {m["page"]}')
    return F


def page(S, plant):
    t = lambda k, cls: f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731

    def head(k, cls):
        lab, d = S[k].split(' · ')
        return f'<div class="t {cls}" data-el="{k}">{escape(lab)} · <span class="nb">{escape(d)}</span></div>'
    rows = []
    for g in ('999', '913'):
        rows.append(f'<div class="grp">{t("grp.bfs" if g == "999" else "grp.bvf", "gl")}</div>')
        i = 1
        while f'row.{g}.{i}.gift' in S:
            k = f'row.{g}.{i}'
            rows.append(f'<div class="r">{t(k + ".gift", "gift")}{t(k + ".first", "first")}{t(k + ".amended", "amd")}</div>')
            i += 1
    extra = {'foot_small': '[data-el="foot.made"]{font-size:17px}', 'overlap': '[data-el="band.why"]{margin-top:-60px}',
             'title_long': '.title{font-size:66px}', 'margin': '.title{margin-left:-60px}',
             'foot_long': '[data-el^="foot."]{font-size:40px}'}.get(plant, '')
    sp = lambda k: f'<span data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:22px 26px;display:flex;flex-direction:column}}
.t{{line-height:1.22}}
.kicker{{font-size:23px;font-weight:700;color:{RED};letter-spacing:.3px}}
.title{{font-size:45px;font-weight:800;line-height:1.12;letter-spacing:-.8px;margin-top:8px}}
.rows{{display:flex;flex-direction:column;flex:1 1 auto;margin-top:16px;border-top:4px solid {INK}}}
.heads,.r{{display:grid;grid-template-columns:840px 215px 1fr;column-gap:18px;align-items:baseline}}
.heads{{padding:10px 0 6px}}
.ch{{font-size:25px;font-weight:800}} .ch.a{{color:{RED}}}
.grp{{margin-top:8px;padding:4px 0;border-top:2px solid {INK}}}
.gl{{font-size:23px;font-weight:700;color:{MUTED}}}
.r{{padding:5px 0}}
.gift{{font-size:23px}}
.first{{font-size:25px;font-weight:800}}
.amd{{font-size:25px;font-weight:800;color:{RED}}}
.band{{margin-top:10px;border-top:4px solid {INK};background:{TINT};padding:8px 14px}}
.bt{{font-size:24px;font-weight:700;margin-top:5px}} .bt.base{{font-size:26px;font-weight:800}}
.foot{{border-top:3px solid {INK};padding-top:8px;margin-top:12px}}
.ft{{font-size:23px;color:{MUTED}}} .ft.b{{color:{INK};font-weight:700}}
.nb{{white-space:nowrap}}
{extra}
</style></head><body><div class="wrap">
{t('kicker', 'kicker')}{t('title', 'title')}
<div class="rows">
<div class="heads"><div></div>{head('col.first', 'ch')}{head('col.amended', 'ch a')}</div>
{''.join(rows)}
<div class="band">{t('band.base', 'bt base')}{t('band.why', 'bt')}{t('band.still', 'bt')}{t('band.memo', 'bt')}{t('band.refund', 'bt')}{t('band.other', 'bt')}</div>
</div>
<div class="foot">{t('foot.bills', 'ft b')}<div class="t ft b">{sp('foot.position')} {sp('foot.why')}</div><div class="t ft">{sp('foot.made')} {sp('foot.src')}</div></div>
</div></body></html>"""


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--html-only', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    ap.add_argument('--elements', default=str(HERE.parent / 'elements.tsv'))
    a = ap.parse_args()
    S = {e['element_id']: e['text'] for e in tsv(a.elements) if e['drawn'] == 'yes'}
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build.py: {out / n} exists')
    (out / 'figure.html').write_text(page(S, a.plant), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure.html ({len(S)} texts); no browser opened')
        return
    spw, chrome = browser(a.chrome)
    with spw() as pw:
        b, p = open_page(pw, chrome, out / 'figure.html')
        if a.plant == 'text':
            p.evaluate("() => { const e = document.querySelector('[data-el=\\'title\\']'); e.textContent = e.textContent.replace('12 gifts', '13 gifts'); }")
        if a.plant == 'nobreak':
            p.evaluate("() => { const s = document.querySelector('.nb'); const t = s.textContent; s.textContent = ''; s.append(t.slice(0, 3), document.createElement('br'), t.slice(3)); }")
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, {'max_lines': {'title': 3}, 'foot_prefix': 'foot.', 'foot_lines': 99})
        ys = sorted({round((q['y0'] + q['y1']) / 2) for t in m['texts'] if t['el'].startswith('foot.') for q in t['lines']})
        flines = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 8]
        if len(flines) > 6:
            F.append(f'foot lines {len(flines)} > 6')
        got = {t['el']: t['text'] for t in m['texts']}
        for k, v in S.items():
            if got.get(k) != v:
                F.append(f'read-back {k}: the page does not print its row of elements.tsv')
        for k in got:
            if k not in S:
                F.append(f'read-back {k}: drawn but not a drawn row of elements.tsv')
        lay = ['element\tfont_px_on_1500\tpx_at_560\tlines\tx\ty\tw\th']
        for t in m['texts']:
            lay.append(f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 560 / PAGE:.2f}\t{len(t["lines"])}\t{t["x"]:.1f}\t{t["y"]:.1f}\t{t["w"]:.1f}\t{t["h"]:.1f}')
        (out / 'layout.tsv').write_text('\n'.join(lay) + '\n')
        if a.render and not F:
            p.screenshot(path=str(out / 'figure.png'), full_page=False)
        b.close()
    mn = min(t['fs'] for t in m['texts']) * 560 / PAGE
    for f in F:
        print('FAULT', f)
    if F:
        print(f'build: FAIL ({len(F)} faults)')
        sys.exit(1)
    print(f'build: PASS ({len(m["texts"])} texts read back equal to elements.tsv, {len(m["nb"])} unbreakable spans; smallest {mn:.2f} px at 560; '
          f'foot {len(flines)} lines{"; figure.png written" if a.render else ""})')


if __name__ == '__main__':
    main()
