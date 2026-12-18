"""Draws the card from elements.tsv and record.tsv: figure.html (the fonts written into it), then opens it in Chrome through Playwright
for Python and tests the layout; with --render it also writes figure.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) and
layout.tsv (every text: size, place, lines).
The card: one row for each of the committee's 24 members, the 23 who spoke first in the order of their first speaker label in the
webcast captions, then the one member with no label; in each row the sum on each of the three lines. A row is marked red when the
member spoke (record.tsv M<k>.spoke = 1) and has a gift on at least one line (M<k>.any = 1). Four bars carry the one comparison, the 23 beside the
senators not on the committee on two measures (record.tsv N.any23, L.emp_n23, N.spoke, R.rest_any, R.rest_emp, R.rest_n), each as long as
its share. Three bars draw where the employees' line went, by kind of committee (record.tsv K*.cents).
Tests: every text at least 22 px on the 1500 page; no text outside the margin; no two texts overlapping; the title at most 3 lines;
no break inside a run of the pattern NOBREAK; every drawn text read back from the page equal to its row of elements.tsv; every red row
on a member whose record row has a gift, and every member with a gift red; each bar as long as its record share; no empty band over
90 px between two drawn things.
--plant <name> plants a fault, each for its own test, which must then fail: small (size), margin, overlap, title_long (the title's
lines), nobreak, text (read-back), red (a row red without a record row), bar (a bar off its share), band (an empty band),
test_small (the line of the exact test in type smaller than the bars' labels), test_lines (that line on more than one line).
The line of the exact test (cmp.test) stands directly under the four bars, on one line, in type no smaller than the bars' labels.
A text whose row in elements.tsv is not drawn (tbl.nospeak when every member spoke) is left out of the page.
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
PAPER, INK, MUTED, RULE = '#f6f3ec', '#1c1d1b', '#55584f', '#cfcabd'
RED, TINT = '#c8102e', '#f6dede'
KIND_COLOURS = ['#1c1d1b', '#6b6e66', '#a7a497']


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
                     r'|[0-9]+ of (?:the )?[0-9]+|[0-9]+%|Anthropic, PBC|FEC-[0-9]+|p = [0-9.]*[0-9]')


def txt(s):
    """Escapes a string and wraps every dollar amount, date, count and share in one unbreakable span."""
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], bars: [], rows: [], blocks: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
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
    const q = b.getBoundingClientRect(); const t = b.parentElement.getBoundingClientRect();
    out.bars.push({id: b.dataset.bar, share: parseFloat(b.dataset.share), w: q.width, track: t.width});
  }
  for (const r of document.querySelectorAll('[data-row]')) {
    out.rows.push({id: r.dataset.row, red: r.classList.contains('red')});
  }
  for (const e of document.querySelectorAll('.blk')) { const q = e.getBoundingClientRect(); out.blocks.push([q.top, q.bottom]); }
  return out;
}"""


def faults_of(m):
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
    for t in m['texts']:
        if t['el'] == 'title' and len(t['lines']) > 3:
            F.append(f'lines title: {len(t["lines"])} > 3')
    fs = {t['el']: t for t in m['texts']}
    if 'cmp.test' in fs:
        T = fs['cmp.test']
        labels = [fs[k]['fs'] for k in fs if re.fullmatch(r'cmp\.(any|emp)\.(label|com\.who|rest\.who)', k)]
        if len(T['lines']) != 1:
            F.append(f'lines cmp.test: {len(T["lines"])}, not one')
        if labels and T['fs'] + 1e-6 < max(labels):
            F.append(f'size cmp.test {T["fs"]}px, smaller than the bars\' labels ({max(labels)}px)')
        bars = [fs[k] for k in fs if re.fullmatch(r'cmp\.(any|emp)\.(com|rest)\.(who|value)', k)]
        if bars and (T['y'] < max(b['y'] + b['h'] for b in bars) - 0.5 or T['y'] - max(b['y'] + b['h'] for b in bars) > 30):
            F.append('place cmp.test: not directly under the four bars')
    for s in m['nb']:
        if s['parts'] != 1:
            F.append(f'break inside "{s["text"]}" ({s["el"]})')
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


def members(R):
    out = []
    k = 1
    while f'M{k}.name' in R:
        out.append(k)
        k += 1
    return out


def page(S, R, plant):
    t = lambda k, cls: f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    ks = members(R)
    rows = []
    for k in ks:
        red = R[f'M{k}.any'] == '1' and R[f'M{k}.spoke'] == '1'
        if plant == 'red' and R[f'M{k}.any'] == '0':
            red, plant = True, 'red_done'
        spoke = R[f'M{k}.spoke'] == '1'
        cls = 'row' + (' red' if red else '') + ('' if spoke else ' nospk')
        cells = ''.join(t(f'row.{k}.{ln}', 'amt' + (' zero' if int(R[f'M{k}.{ln}_cents']) <= 0 else '')) for ln in ('emp', 'pac', 'lob'))
        rows.append(f'<div class="{cls}" data-row="M{k}">{t(f"row.{k}.name", "nm")}{cells}</div>')
    n_spoke = sum(1 for k in ks if R[f'M{k}.spoke'] == '1')
    half = (n_spoke + 1) // 2
    spoke_rows = [r for r, k in zip(rows, ks) if R[f'M{k}.spoke'] == '1']
    other_rows = [r for r, k in zip(rows, ks) if R[f'M{k}.spoke'] != '1']
    colA, colB = spoke_rows[:half], spoke_rows[half:]
    head = (f'<div class="row hd">{t("hd.name", "ch")}{t("hd.emp", "ch r")}{t("hd.pac", "ch r")}{t("hd.lob", "ch r")}</div>')
    head2 = head.replace('data-el="hd.', 'data-el="hd2.')
    shares = {('any', 'com'): (R['N.any23'], R['N.spoke']), ('emp', 'com'): (R['L.emp_n23'], R['N.spoke']),
              ('any', 'rest'): (R['R.rest_any'], R['R.rest_n']), ('emp', 'rest'): (R['R.rest_emp'], R['R.rest_n'])}
    bars = []
    for ms in ('any', 'emp'):
        rows2 = []
        for g in ('com', 'rest'):
            a_, b_ = shares[(ms, g)]
            share = int(a_) / int(b_)
            drawn = share * 0.8 if (plant == 'bar' and (ms, g) == ('any', 'com')) else share
            rows2.append(f'<div class="cr">{t(f"cmp.{ms}.{g}.who", "cw")}<div class="track"><div class="bar {g}" data-bar="C.{ms}.{g}" '
                         f'data-share="{share}" style="width:{drawn * 100:.4f}%"></div></div>{t(f"cmp.{ms}.{g}.value", "cv")}</div>')
        bars.append(f'<div class="cm">{t(f"cmp.{ms}.label", "cl")}<div>{"".join(rows2)}</div></div>')
    kinds = []
    i = 1
    while f'K{i}.cents' in R:
        share = int(R[f'K{i}.cents']) / int(R['K.total_cents'])
        kinds.append(f'<div class="kr">{t(f"kind.{i}.label", "kl")}<div class="track kt"><div class="bar kb" data-bar="K{i}" '
                     f'data-share="{share}" style="width:{share * 100:.4f}%"></div></div>{t(f"kind.{i}.value", "kv")}</div>')
        i += 1
    extra = {'small': '[data-el="foot.src"]{font-size:18px}', 'overlap': '[data-el="big.label"]{margin-top:-70px}',
             'title_long': '.title{font-size:84px}', 'margin': '.kicker{margin-left:-60px}',
             'band': '.against{margin-top:200px}', 'test_small': '.ctest{font-size:20px}',
             'test_lines': '.ctest{white-space:normal;width:700px}'}.get(plant, '')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:26px 30px;display:flex;flex-direction:column}}
.t{{line-height:1.2}}
.kicker{{font-size:24px;font-weight:700;color:{RED};letter-spacing:.3px}}
.top{{display:flex;gap:26px;margin-top:10px;align-items:stretch}}
.title{{font-size:43px;font-weight:800;line-height:1.12;letter-spacing:-.8px;flex:1 1 auto}}
.big{{flex:0 0 330px;background:{TINT};padding:12px 18px;display:flex;flex-direction:column;justify-content:center}}
.bn{{font-size:110px;font-weight:800;color:{RED};letter-spacing:-3px;line-height:1.08}}
.bl{{font-size:24px;font-weight:700;margin-top:10px}}
.lines{{margin-top:10px;display:grid;grid-template-columns:1.35fr 0.75fr 1.2fr;column-gap:22px;border-top:4px solid {INK};padding-top:10px}}
.ln .lt{{font-size:22px;font-weight:700}} .ln .ls{{font-size:32px;font-weight:800;margin-top:0}} .ln .lc{{font-size:23px;color:{MUTED}}}
.tbl{{margin-top:8px;display:grid;grid-template-columns:1fr 1fr;column-gap:26px}}
.tcap{{grid-column:1 / span 2;font-size:23px;font-weight:700;color:{MUTED};margin-bottom:4px}}
.row{{display:grid;grid-template-columns:268px 152px 112px 128px;column-gap:6px;align-items:center;border-top:2px solid {RULE};height:33px;padding-left:10px;padding-right:4px;border-left:8px solid transparent}}
.row.red{{border-left-color:{RED}}} .row.red .nm{{color:{RED}}}
.row.hd{{border-top:none;height:50px;align-items:end;padding-bottom:4px}}
.ch{{font-size:22px;font-weight:800;color:{MUTED};line-height:1.05}} .r{{text-align:right}}
.nm{{font-size:23px;font-weight:800;white-space:nowrap}}
.amt{{font-size:22px;font-weight:700;text-align:right;white-space:nowrap}} .amt.zero{{color:#8d8a80;font-weight:400}}
.nospk{{background:#ebe7dc}} .nospk .nm{{font-weight:700}}
.ns{{grid-column:1 / span 2;display:grid;grid-template-columns:1fr 1fr;column-gap:34px;margin-top:6px}}
.nsn{{font-size:22px;color:{MUTED};align-self:center}}
.cmpbox{{margin-top:10px;border-top:4px solid {INK};padding-top:8px}}
.chd{{font-size:24px;font-weight:800;margin-bottom:4px}}
.cm{{display:grid;grid-template-columns:400px 1fr;column-gap:16px;align-items:center;margin-top:4px}}
.cl{{font-size:23px;font-weight:700}}
.cr{{display:grid;grid-template-columns:250px 1fr 230px;column-gap:14px;align-items:center;height:31px}}
.cw{{font-size:22px;font-weight:700;color:{MUTED}}} .cv{{font-size:26px;font-weight:800}}
.ctest{{font-size:23px;font-weight:700;margin-top:4px;white-space:nowrap}}
.track{{height:24px;background:#e4e0d5;position:relative}}
.bar{{height:24px}} .bar.com{{background:{RED}}} .bar.rest{{background:{INK}}}
.against{{margin-top:10px;border-top:4px solid {INK};padding-top:8px;display:grid;grid-template-columns:1.55fr 1fr;column-gap:30px}}
.ahd{{font-size:23px;font-weight:800;margin-bottom:4px}}
.kr{{display:grid;grid-template-columns:400px 1fr 196px;column-gap:12px;align-items:center;height:32px}}
.kl{{font-size:22px;font-weight:700;white-space:nowrap}} .kv{{font-size:22px;font-weight:700;text-align:right}}
.kt{{height:20px}} .kb{{height:20px;background:{INK}}}
.none{{font-size:24px;font-weight:700}}
.why{{font-size:26px;font-weight:800;margin-top:6px}}
.foot{{margin-top:auto;border-top:3px solid {INK};padding-top:6px}}
.ft{{font-size:22px;color:{MUTED}}}
.nb{{white-space:nowrap}}
{extra}
</style></head><body><div class="wrap">
<div class="blk">{t('kicker', 'kicker')}</div>
<div class="top blk">{t('title', 'title')}<div class="big">{t('big.num', 'bn')}{t('big.label', 'bl')}</div></div>
<div class="cmpbox blk">{t('cmp.head', 'chd')}{''.join(bars)}{t('cmp.test', 'ctest')}</div>
<div class="lines blk"><div class="ln">{t('line.emp.what', 'lt')}{t('line.emp.sum', 'ls')}{t('line.emp.count', 'lc')}</div>
<div class="ln">{t('line.pac.what', 'lt')}{t('line.pac.sum', 'ls')}{t('line.pac.count', 'lc')}</div>
<div class="ln">{t('line.lob.what', 'lt')}{t('line.lob.sum', 'ls')}{t('line.lob.count', 'lc')}</div></div>
<div class="tbl blk">{t('tbl.cap', 'tcap')}<div>{head}{''.join(colA)}</div><div>{head2}{''.join(colB)}</div>
<div class="ns"><div>{''.join(other_rows)}</div>{t('tbl.nospeak', 'nsn') if 'tbl.nospeak' in S else ''}</div></div>
<div class="against blk"><div class="went">{t('against.head', 'ahd')}{''.join(kinds)}</div>
<div class="other">{t('against.none', 'none')}{t('against.why', 'why')}</div></div>
<div class="foot blk">{t('foot.dates', 'ft')}{t('foot.src', 'ft')}</div>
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
    S = {e['element_id']: e['text'] for e in tsv(a.elements) if e['drawn'] == 'yes'}
    R = {r['id']: r['value'] for r in tsv(a.record)}
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build.py: {out / n} exists')
    want = dict(S)
    (out / 'figure.html').write_text(page(S, R, a.plant), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure.html ({len(want)} texts); no browser opened')
        return
    spw, chrome = browser(a.chrome)
    with spw() as pw:
        b, p = open_page(pw, chrome, out / 'figure.html')
        if a.plant == 'text':
            p.evaluate("() => { const e = document.querySelector('[data-el=\\'big.num\\']'); e.textContent = e.textContent.replace(/[0-9]+/, '18'); }")
        if a.plant == 'nobreak':
            p.evaluate("() => { const s = document.querySelector('.nb'); const t = s.textContent; s.textContent = ''; s.append(t.slice(0, 3), document.createElement('br'), t.slice(3)); }")
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m)
        got = {}
        for x in m['texts']:
            got.setdefault(x['el'], x['text'])
        for k, v in want.items():
            if got.get(k) != v:
                F.append(f'read-back {k}: the page does not print its row of elements.tsv')
        for k in got:
            if k not in want:
                F.append(f'read-back {k}: drawn but not a drawn row of elements.tsv')
        for r in m['rows']:
            if r['red'] != (R[f'{r["id"]}.any'] == '1' and R[f'{r["id"]}.spoke'] == '1'):
                F.append(f'red {r["id"]}: drawn {"red" if r["red"] else "plain"}, its record rows say any = {R[r["id"] + ".any"]}, '
                         f'spoke = {R[r["id"] + ".spoke"]}')
        for q in m['bars']:
            if abs(q['w'] - q['share'] * q['track']) > 0.6:
                F.append(f'bar {q["id"]}: {q["w"]:.1f} px, its share {q["share"]:.4f} of {q["track"]:.1f} px')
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
    print(f'build: PASS ({len(m["texts"])} texts read back equal to elements.tsv, {len(m["rows"])} rows '
          f'({sum(r["red"] for r in m["rows"])} red, each on a record row with a gift), {len(m["bars"])} bars at their shares, '
          f'{len(m["nb"])} unbreakable spans; smallest {mn:.0f} px on the 1500 page; widest empty band {gap:.0f} px'
          f'{"; figure.png written" if a.render else ""})')


if __name__ == '__main__':
    main()
