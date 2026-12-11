"""Draws the card from elements.tsv and record.tsv: figure.html (the fonts written into it), then opens it in Chrome through Playwright
for Python and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) and
layout.tsv (every text: size, place, lines). Each giver's two marks stand on one axis of September 2026 at the day of the record row
stand for (received, refunded); the strip draws one square for each committee with a giver who lists Anthropic, filled for each with a
refund line to such a giver. Tests: every text at least 8.5 px when the picture is shown 560 pixels wide; no text outside the page's
margin; no two texts overlapping; the title at most 4 lines; the foot at most 5 lines; no break inside a run of the pattern NOBREAK;
every drawn text read back from the page equal to its row of elements.tsv; every mark read back at the place of its record row.
--plant <name> plants a fault, each for its own test, which must then fail: foot_small (size), margin, overlap, title_long (the title's
lines), nobreak (a break inside a run of NOBREAK), text (read-back), mark (a mark moved off its day).
--variant alt draws the rows of elements.tsv marked drawn=alt as well (the alternate card).
--html-only writes figure.html and opens no browser.
Usage: python3 -I -B build/build.py --outdir <new folder> [--render | --measure | --html-only] [--variant main|alt] [--chrome <path>] [--plant <name>]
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


NOBREAK = re.compile(r'\$[0-9][0-9,.]*|(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}(?:, [0-9]{4})?'
                     r'|[0-9]+ of [0-9]+|[0-9]+ to [0-9]+ days|[0-9]+ days|FEC-[0-9]+|line 20\(a\)|Anthropic, PBC|[PG]2030 \([a-z]+\)')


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


PAGE_BODY = None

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



TL_W = 740          # the width of the axis of September 2026 in each row
DOT = 24
MARKS_JS = r"""() => {
  const out = {marks: [], squares: {}, axes: []};
  for (const e of document.querySelectorAll('[data-mark]')) { const q = e.getBoundingClientRect(); const ax = e.closest('.tl').getBoundingClientRect();
    out.marks.push({id: e.dataset.mark, cx: q.left + q.width / 2 - ax.left, w: ax.width}); }
  for (const e of document.querySelectorAll('[data-sq]')) { const k = e.dataset.sq; out.squares[k] = (out.squares[k] || 0) + 1; }
  return out;
}"""


def day_x(iso_date):
    return (int(iso_date[8:10]) - 1) / 29 * TL_W


def page(S, R, variant, plant):
    t = lambda k, cls: f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k, cls='': f'<span class="{cls}" data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    rows = []
    i = 1
    while f'row.{i}.giver' in S:
        rec, ref = R[f'G{i}.received'], R[f'G{i}.refunded']
        x0, x1 = day_x(rec), day_x(ref)
        if plant == 'mark' and i == 1:
            x1 += 40
        same = rec == ref
        lab = []
        if same:
            lab.append(f'<div class="t ml" data-el="row.{i}.both" style="right:{TL_W - x1 - DOT / 2:.1f}px;text-align:right">{txt(S[f"row.{i}.both"])}</div>')
        else:
            lab.append(f'<div class="t ml" data-el="row.{i}.rec" style="right:{TL_W - x0 - DOT / 2:.1f}px;text-align:right">{txt(S[f"row.{i}.rec"])}</div>')
            lab.append(f'<div class="t ml" data-el="row.{i}.ref" style="left:{x1 - DOT / 2:.1f}px">{txt(S[f"row.{i}.ref"])}</div>')
        mid = (x0 + x1) / 2
        rows.append(f'''<div class="r">
<div class="gv">{t(f"row.{i}.giver", "gn")}{t(f"row.{i}.occ", "occ")}</div>
<div class="tl"><div class="base"></div><div class="br" style="left:{x0:.1f}px;width:{x1 - x0:.1f}px"></div>
<div class="dot rec" data-mark="G{i}.received" style="left:{x0 - DOT / 2:.1f}px"></div>
<div class="dot ref{' half' if same else ''}" data-mark="G{i}.refunded" style="left:{x1 - DOT / 2:.1f}px"></div>
<div class="t days" data-el="row.{i}.days" style="left:{mid - 90:.1f}px">{txt(S[f"row.{i}.days"])}</div>
{''.join(lab)}</div>
<div class="am">{t(f"row.{i}.amtP", "amt")}{t(f"row.{i}.amtG", "amt")}</div></div>''')
        i += 1
    n_all = int(R['B.with_giver'])
    n_ref = int(R['B.with_refund'])
    sq = ['<div class="sq this" data-sq="this"></div>'] + ['<div class="sq ref" data-sq="refund"></div>'] * (n_ref - 1) + \
         ['<div class="sq" data-sq="none"></div>'] * (n_all - n_ref)
    alt = ''
    if variant == 'alt':
        alt = f'<div class="alt">{t("alt.label", "bl")}{t("alt.second", "bt")}</div>'
    extra = {'foot_small': '[data-el="foot.made"]{font-size:17px}', 'overlap': '[data-el="big.label"]{margin-top:-60px}',
             'title_long': '.title{font-size:100px}', 'margin': '.kicker{margin-left:-60px}'}.get(plant, '')
    if variant == 'alt':   # the alternate holds one more strip: the same marks, a little less air
        extra += ('.r,.tl{height:90px} .days{top:2px} .base{top:43px} .br{top:41px} .dot{top:32px} .ml{top:58px} .box{padding-top:6px} '
                  '.st{margin-top:3px} .strip{margin-top:6px;padding:8px 16px} .bl2{margin-bottom:4px} .rows{margin-top:10px}')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:24px 28px;display:flex;flex-direction:column}}
.t{{line-height:1.2}}
.kicker{{font-size:23px;font-weight:700;color:{RED};letter-spacing:.3px}}
.top{{display:flex;gap:24px;margin-top:10px;align-items:stretch}}
.title{{font-size:43px;font-weight:800;line-height:1.13;letter-spacing:-.7px;flex:1 1 auto}}
.big{{flex:0 0 340px;background:{TINT};padding:10px 18px;display:flex;flex-direction:column;justify-content:center}}
.bn{{font-size:104px;font-weight:800;color:{RED};letter-spacing:-3px;line-height:1}}
.bl{{font-size:24px;font-weight:700;margin-top:14px}}
.rows{{margin-top:14px;border-top:4px solid {INK}}}
.hd,.r{{display:grid;grid-template-columns:300px {TL_W}px 1fr;column-gap:26px;align-items:center}}
.hd{{padding:8px 0 2px}}
.ch{{font-size:23px;font-weight:800}}
.axl{{position:relative;height:30px}}
.axl .t{{position:absolute;top:0;font-size:23px;font-weight:700;color:{MUTED}}}
.r{{border-top:2px solid #cfcabd;height:104px}}
.gn{{font-size:27px;font-weight:800}} .occ{{font-size:23px;color:{MUTED}}}
.tl{{position:relative;height:104px;width:{TL_W}px}}
.base{{position:absolute;left:0;right:0;top:51px;height:2px;background:#cfcabd}}
.br{{position:absolute;top:49px;height:6px;background:{INK}}}
.dot{{position:absolute;top:{52 - DOT / 2}px;width:{DOT}px;height:{DOT}px;border-radius:50%}}
.dot.rec{{background:{INK}}} .dot.ref{{background:{RED}}} .dot.half{{clip-path:inset(0 0 0 50%)}}
.days{{position:absolute;top:8px;width:180px;text-align:center;font-size:25px;font-weight:800}}
.ml{{position:absolute;top:68px;font-size:23px;white-space:nowrap}}
.am .amt{{font-size:23px;font-weight:700}}
.box{{margin-top:6px;border-top:4px solid {INK};padding:10px 0 4px}}
.st{{font-size:25px;font-weight:700;margin-top:6px}} .st.lead{{font-size:27px;font-weight:800;margin-top:0}}
.st .add{{font-weight:400}}
.strip{{margin-top:10px;background:{TINT};padding:12px 16px;display:grid;grid-template-columns:{47 * 19}px 1fr;column-gap:24px;align-items:center}}
.sqs{{display:flex;flex-wrap:wrap;gap:3px;width:{47 * 19}px}}
.sq{{width:16px;height:16px;background:#fff;border:1.5px solid #b9b3a5}}
.sq.ref{{background:{INK};border-color:{INK}}} .sq.this{{background:{RED};border-color:{RED}}}
.bl2{{font-size:23px;font-weight:700;color:{MUTED};grid-column:1 / span 2;margin-bottom:8px}}
.bt{{font-size:25px;font-weight:800}} .bt2{{font-size:24px;font-weight:700;margin-top:8px}}
.alt{{margin-top:8px;border-left:6px solid {INK};padding:4px 0 4px 14px}}
.alt .bl{{font-size:23px;color:{MUTED};margin:0}} .alt .bt{{font-size:24px;font-weight:700}}
.foot{{margin-top:auto;border-top:3px solid {INK};padding-top:8px}}
.ft{{font-size:23px;color:{MUTED}}}
.nb{{white-space:nowrap}}
{extra}
</style></head><body><div class="wrap">
{t('kicker', 'kicker')}
<div class="top">{t('title', 'title')}<div class="big">{t('big.num', 'bn')}{t('big.label', 'bl')}</div></div>
<div class="rows">
<div class="hd">{t('head.givers', 'ch')}<div class="axl"><div class="t" data-el="axis.start" style="left:0">{txt(S['axis.start'])}</div>
<div class="t" data-el="axis.month" style="left:{TL_W / 2 - 110}px;width:220px;text-align:center">{txt(S['axis.month'])}</div>
<div class="t" data-el="axis.end" style="right:0">{txt(S['axis.end'])}</div></div>{t('head.amount', 'ch')}</div>
{''.join(rows)}
</div>
<div class="box">{t('stmt.reason', 'st lead')}{t('stmt.limit', 'st')}{t('stmt.own', 'st')}<div class="t st">{sp('stmt.notshown')} {sp('stmt.pac', 'add')}</div></div>
<div class="strip">{t('base.label', 'bl2')}<div class="sqs">{''.join(sq)}</div><div>{t('base.rate', 'bt')}{t('base.whole', 'bt2')}</div></div>
{alt}
<div class="foot"><div class="t ft">{sp('foot.src')} {sp('foot.made')}</div></div>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--html-only', action='store_true')
    ap.add_argument('--variant', default='main', choices=['main', 'alt'])
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    ap.add_argument('--elements', default=str(HERE.parent / 'elements.tsv'))
    ap.add_argument('--record', default=str(HERE.parent / 'record.tsv'))
    a = ap.parse_args()
    want = {'yes'} | ({'alt'} if a.variant == 'alt' else set())
    S = {e['element_id']: e['text'] for e in tsv(a.elements) if e['drawn'] in want}
    R = {r['id']: r['value'] for r in tsv(a.record)}
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build.py: {out / n} exists')
    (out / 'figure.html').write_text(page(S, R, a.variant, a.plant), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure.html ({len(S)} texts); no browser opened')
        return
    spw, chrome = browser(a.chrome)
    with spw() as pw:
        b, p = open_page(pw, chrome, out / 'figure.html')
        if a.plant == 'text':
            p.evaluate("() => { const e = document.querySelector('[data-el=\\'title\\']'); e.textContent = e.textContent.replace('$35,000', '$36,000'); }")
        if a.plant == 'nobreak':
            p.evaluate("() => { const s = document.querySelector('.nb'); const t = s.textContent; s.textContent = ''; s.append(t.slice(0, 3), document.createElement('br'), t.slice(3)); }")
        m = p.evaluate(MEASURE_JS)
        mk = p.evaluate(MARKS_JS)
        F = faults_of(m, {'max_lines': {'title': 4}})
        ys = sorted({round((q['y0'] + q['y1']) / 2) for t in m['texts'] if t['el'].startswith('foot.') for q in t['lines']})
        flines = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 8]
        if len(flines) > 5:
            F.append(f'foot lines {len(flines)} > 5')
        got = {t['el']: t['text'] for t in m['texts']}
        for k, v in S.items():
            if got.get(k) != v:
                F.append(f'read-back {k}: the page does not print its row of elements.tsv')
        for k in got:
            if k not in S:
                F.append(f'read-back {k}: drawn but not a drawn row of elements.tsv')
        for q in mk['marks']:
            want_x = day_x(R[q['id']])
            if abs(q['cx'] - want_x) > 0.6 or abs(q['w'] - TL_W) > 0.6:
                F.append(f'mark {q["id"]} at {q["cx"]:.1f} px, its record day {R[q["id"]]} is at {want_x:.1f} px')
        nmarks = len(mk['marks'])
        if nmarks != 2 * sum(1 for k in S if k.endswith('.giver')):
            F.append(f'marks {nmarks}: not two per giver')
        sqs = mk['squares']
        if sqs.get('this', 0) + sqs.get('refund', 0) != int(R['B.with_refund']) or sum(sqs.values()) != int(R['B.with_giver']) or sqs.get('this') != 1:
            F.append(f'squares {sqs} differ from B.with_refund {R["B.with_refund"]} of B.with_giver {R["B.with_giver"]}')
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
    print(f'build: PASS ({len(m["texts"])} texts read back equal to elements.tsv, {nmarks} marks on the days of the record rows, '
          f'{sum(sqs.values())} squares ({sqs.get("this", 0) + sqs.get("refund", 0)} filled), {len(m["nb"])} unbreakable spans; '
          f'smallest {mn:.2f} px at 560; foot {len(flines)} lines{"; figure.png written" if a.render else ""})')


if __name__ == '__main__':
    main()
