"""Draws the card from elements.tsv and record/crops: figure.html (fonts and crops written into it), then opens it in Chrome through Playwright
for Python and tests it; with --render it also writes figure.png (the page at scale 2: 3000 pixels wide) and layout.tsv.
Tests, at the size of a picture shown 390 pixels wide: every text at least 9 px and the letters of every crop at least 9 px; no text outside the
margin; no two texts overlapping and no text on a crop or a mark; the title at most 3 lines, the foot at most 4; no break inside a date or a count;
every text read back equal to its row of elements.tsv and no text drawn without a row; every mark drawn once for its row, in its color, the squares
of one size, as many red squares as record/lobbyists.tsv has rows with the board comment, the dots of the time line in the order of the dates and
equally spaced; each crop the bytes of its png in record/crops and that png the one crops.tsv names, rendered from a saved original whose sha256
is the one record/originals/originals.tsv names; each highlight at its place on its crop; no crop reaching the head of its page (the House and
Senate office addresses) and no address in the text a crop holds; the dates of the time line and of the labels equal to record/events.tsv.
--plant <name> plants a fault its own test must refuse: small, margin, overlap, title_long, text, extra_text, mark_more, mark_less, third_red,
mark_size, dot, wrong_date, crop_swap, crop_small, highlight_off.
Usage: python3 -I -B build/build.py --outdir <folder> [--render | --measure | --html-only] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import base64
import hashlib
import re
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
W, H = 1500, 2360
MARGIN = 44
PAPER, INK, MUTED, GREY = '#f6f3ec', '#1c1d1b', '#4f524a', '#cdc7ba'
RED, TINT = '#c8102e', '#f6dede'
COL = {'red': RED, 'ink': INK, 'grey': GREY}
FLOOR = 9
COLW = 690
ADDRESS_WORDS = ['Street', 'Building', 'Washington', 'DC 205', 'PMB', 'San Francisco', 'Suite', 'Avenue', 'Address', 'Zip']


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = base64.b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


NOBREAK = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|[0-9]{4} Q[1-4]|LD-203|[0-9]+ others|AnthroPAC\'s')


def txt(s):
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


def load():
    rows = tsv(E / 'elements.tsv')
    return {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}, [e for e in rows if e['kind'] != 'text']


def crops():
    return {r['crop']: r for r in tsv(E / 'record' / 'crops' / 'crops.tsv')}


FILER_SCALE = 3.05   # the filer crop: CSS pixels of the card per pixel of the page (its letters 9.5 px at 390); the comment crop fills the column


def scale_of(r):
    return FILER_SCALE if r['crop'].endswith('_filer') else COLW / float(r['clip_x_y_w_h_page_px'].split(',')[2])


def page(S, K):
    t = lambda k, cls='': f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    C = crops()

    def crop(cid):
        r = C[cid]
        x, y, w, h = map(float, r['clip_x_y_w_h_page_px'].split(','))
        k = scale_of(r)
        b = base64.b64encode((E / 'record' / r['png']).read_bytes()).decode()
        hs = ''
        if r['highlights_x_y_w_h_page_px'] != '-':
            hs = ''.join(f'<i class="hl" data-mk="hl.{cid}.{i}" style="left:{q[0] * k:.2f}px;top:{q[1] * k:.2f}px;width:{q[2] * k:.2f}px;height:{q[3] * k:.2f}px"></i>'
                         for i, q in enumerate([list(map(float, z.split(','))) for z in r['highlights_x_y_w_h_page_px'].split(';')], 1))
        return (f'<div class="cw" data-crop="{cid}" style="width:{w * k:.2f}px;height:{h * k:.2f}px"><img data-mk="crop.{cid}" alt="" '
                f'style="width:{w * k:.2f}px;height:{h * k:.2f}px" src="data:image/png;base64,{b}">{hs}</div>')
    docs = ''.join(f'<div class="dcol">{t(f"doc{k}.label", "dlab")}{t(f"doc{k}.who", "dwho")}{crop(f"r{k}_filer")}{crop(f"r{k}_comment")}</div>' for k in (1, 2))
    sq = [m for m in K if m['kind'] == 'square']
    nred = sum(1 for m in sq if m['value'] == 'red')
    grid = (f'<div class="grid" data-group="sq">' + ''.join(f'<i data-mk="{m["element_id"]}" class="sq {m["value"]}"></i>' for m in sq) + '</div>')
    count = (f'<div class="count">{t("count.head", "ch")}{grid}<div class="clab"><div class="credw" style="width:{nred * 126 - 14 + 330}px">'
             f'{t("count.red", "cred")}{t("count.rednames", "cnames")}</div>{t("count.grey", "cgrey")}</div></div>')
    ev = [m for m in K if m['kind'] == 'dot']
    n = len(ev)
    stops = ''.join(f'<div class="stop {"up" if i % 2 == 0 else "down"}{" first" if i == 0 else (" last" if i == n - 1 else "")}" style="left:{(i + 0.5) / n * 100:.4f}%">{t(m["element_id"].replace(".dot", ".when"), "when" + (" red" if m["value"].startswith("red") else ""))}'
                    f'{t(m["element_id"].replace(".dot", ".what"), "what")}</div>' for i, m in enumerate(ev))
    dots = ''.join(f'<i data-mk="{m["element_id"]}" class="dot {m["value"].split(" ")[0]}" style="left:{(i + 0.5) / n * 100:.4f}%"></i>' for i, m in enumerate(ev))
    line = f'<div class="tl">{t("line.head", "ch")}<div class="stops">{stops}<div class="track" data-track="tl"><i class="axis"></i>{dots}</div></div></div>'
    head = f'<div>{t("kicker", "kicker")}{t("title", "title")}</div>'
    body = f'<div class="docs">{docs}</div>{count}{line}{t("neither", "neither")}<div class="foot" data-box="1">{t("foot", "foott")}</div>'
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts()}\n{CSS}\n</style></head><body><div class="wrap">\n'
            f'{head}\n{body}\n</div></body></html>')


CSS = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:{W}px;height:{H}px;padding:36px 56px 32px;display:flex;flex-direction:column;justify-content:space-between}}
.kicker{{font-size:42px;font-weight:800;color:{RED};line-height:1.1;letter-spacing:-.5px}}
.title{{font-size:80px;font-weight:800;line-height:1.04;letter-spacing:-2.4px;margin-top:12px;margin-bottom:24px;text-wrap:balance}}
.nb{{white-space:nowrap}}
.red{{color:{RED}}}
.docs{{display:flex;justify-content:space-between}}
.dcol{{width:{COLW}px;display:flex;flex-direction:column;gap:16px}}
.dlab{{font-size:36px;font-weight:800;letter-spacing:-.6px;line-height:1.14}}
.dwho{{font-size:36px;color:{MUTED};letter-spacing:-.5px;line-height:1.14;margin-top:-6px}}
.cw{{position:relative;outline:3px solid {GREY};background:#fff}}
.cw img{{display:block}}
.hl{{position:absolute;display:block;background:rgba(200,16,46,.22);mix-blend-mode:multiply;border-bottom:4px solid {RED}}}
.count{{background:{TINT};padding:26px 30px 24px}}
.ch{{font-size:37px;font-weight:800;letter-spacing:-.6px;line-height:1.14;margin-bottom:18px}}
.grid{{display:flex;gap:14px}}
.grid i{{display:block;width:112px;height:112px}}
i.red{{background:{RED}}} i.ink{{background:{INK}}} i.grey{{background:{GREY}}}
.clab{{display:flex;gap:24px;margin-top:16px;align-items:flex-start}}
.credw{{flex:0 0 auto}}
.cred{{font-size:56px;font-weight:800;color:{RED};letter-spacing:-1.6px;line-height:1.04}}
.cnames{{font-size:38px;font-weight:700;color:{RED};letter-spacing:-.6px;margin-top:6px}}
.cgrey{{flex:1 1 auto;font-size:36px;color:{MUTED};letter-spacing:-.5px;line-height:1.16}}
.tl{{}}
.track{{position:relative;height:40px}}
.axis{{position:absolute;left:0;right:0;top:50%;height:4px;margin-top:-2px;background:#8f8a7f;display:block}}
.dot{{position:absolute;top:50%;width:32px;height:32px;margin:-16px 0 0 -16px;border-radius:50%;display:block}}
.stops{{position:relative;height:290px}}
.stops .track{{position:absolute;left:0;right:0;top:122px}}
.stop{{position:absolute;width:340px;transform:translateX(-50%);text-align:center}}
.stop.up{{bottom:176px}} .stop.down{{top:176px}}
.stop.first{{transform:none;text-align:left;margin-left:-16px}}
.stop.last{{transform:translateX(-100%);text-align:right;margin-left:16px}}
.when{{font-size:36px;font-weight:800;letter-spacing:-.6px;line-height:1.1}}
.what{{font-size:35px;letter-spacing:-.5px;line-height:1.12;margin-top:6px}}
.neither{{font-size:47px;font-weight:800;letter-spacing:-1.2px;line-height:1.1;border-left:10px solid {RED};padding-left:22px}}
.foot{{}}
.foott{{font-size:35px;color:#33352f;line-height:1.17;letter-spacing:-.5px}}"""

PLANT_JS = {
    'small': "document.querySelector('.cgrey').style.fontSize = '24px'",
    'margin': "document.querySelector('.kicker').style.marginLeft = '-60px'",
    'overlap': "document.querySelector('.foott').style.marginTop = '-80px'",
    'title_long': "document.querySelector('.title').style.fontSize = '150px'",
    'text': "const e = document.querySelector('[data-el=\"count.head\"]'); e.replaceChildren(e.textContent.replace(/[0-9]+/, '11'))",
    'extra_text': "const e = document.querySelector('.cgrey').cloneNode(true); e.dataset.el = 'count.grey.x'; document.querySelector('.cgrey').after(e)",
    'mark_more': "const m = document.querySelector('.grid i'); m.after(m.cloneNode(true))",
    'mark_less': "const m = [...document.querySelectorAll('.grid i')].pop(); m.remove()",
    'third_red': "const m = document.querySelectorAll('.grid i')[2]; m.className = 'sq red'",
    'mark_size': "const ms = document.querySelectorAll('.grid i'); ms[5].style.width = '90px'",
    'dot': "const d = document.querySelectorAll('.dot')[3]; d.style.left = (parseFloat(d.style.left) + 4) + '%'",
    'wrong_date': "const e = document.querySelector('[data-el=\"tl.e5.when\"]'); e.replaceChildren('July 31, 2026')",
    'crop_swap': "const im = document.querySelectorAll('.cw img'); im[1].src = im[3].src",
    'crop_small': "const w = document.querySelector('.cw'), im = w.querySelector('img'); for (const e of [w, im]) { e.style.width = (parseFloat(e.style.width) * 0.7) + 'px'; e.style.height = (parseFloat(e.style.height) * 0.7) + 'px'; }",
    'highlight_off': "const h = document.querySelector('.hl'); h.style.top = (parseFloat(h.style.top) + 40) + 'px'",
}

MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], marks: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const L = [];
    for (const q of r.getClientRects()) { if (q.width < 0.5 || q.height < 0.5) continue;
      const hit = L.find(a => Math.abs((a.y0 + a.y1) / 2 - (q.top + q.bottom) / 2) < q.height * 0.4);
      if (hit) { hit.x0 = Math.min(hit.x0, q.left); hit.x1 = Math.max(hit.x1, q.right); hit.y0 = Math.min(hit.y0, q.top); hit.y1 = Math.max(hit.y1, q.bottom); }
      else L.push({x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}); }
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), lines: L, text: el.textContent});
  }
  for (const s of document.querySelectorAll('.nb')) out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el,
    parts: [...s.getClientRects()].filter(q => q.width > 0.5).length});
  for (const m of document.querySelectorAll('[data-mk]')) { const q = m.getBoundingClientRect(), tr = m.closest('[data-track]'), cw = m.closest('[data-crop]');
    const t = tr ? tr.getBoundingClientRect() : null, cs = getComputedStyle(m);
    out.marks.push({id: m.dataset.mk, color: cs.backgroundColor, w: q.width, h: q.height, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom,
      track: t ? [t.left, t.top, t.width, t.height] : null, cls: m.className, tag: m.tagName,
      crop: cw ? [cw.dataset.crop, cw.getBoundingClientRect().left, cw.getBoundingClientRect().top] : null, src: m.tagName === 'IMG' ? m.src : null}); }
  return out;
}"""


def rgb(h):
    return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def qdate(v):
    """'2025 Q2' -> the first day of the quarter; '2026-07-30' -> itself."""
    m = re.fullmatch(r'(\d{4}) Q([1-4])', v)
    return f'{m.group(1)}-{(int(m.group(2)) - 1) * 3 + 1:02d}-01' if m else v


def static_faults(S, K):
    """What can be tested without a browser: the record behind the marks and the crops."""
    F = []
    C = crops()
    orig = {r['file']: r for r in tsv(E / 'record' / 'originals' / 'originals.tsv')}
    for cid, r in C.items():
        o = Path(r['original']).name
        if o not in orig or orig[o]['sha256'] != r['original_sha256'] or hashlib.sha256((E / r['original']).read_bytes()).hexdigest() != r['original_sha256']:
            F.append(f'crop {cid}: its original is not the saved original originals.tsv names')
        if hashlib.sha256((E / 'record' / r['png']).read_bytes()).hexdigest() != r['png_sha256']:
            F.append(f'crop {cid}: record/{r["png"]} is not the png crops.tsv names')
        x, y, w, h = map(float, r['clip_x_y_w_h_page_px'].split(','))
        hx, hy, hw, hh = map(float, r['head_x_y_w_h_page_px'].split(','))
        if y < hy + hh and x < hx + hw and x + w > hx:
            F.append(f'crop {cid}: reaches the head of the page, where the office addresses are printed')
        for word in ADDRESS_WORDS:
            if word.lower() in r['texts_in_crop'].lower():
                F.append(f'crop {cid}: holds an address line ("{word}")')
        if float(r['smallest_font_page_px']) * scale_of(r) * 390 / W + 1e-6 < FLOOR:
            F.append(f'crop {cid}: its letters {float(r["smallest_font_page_px"]) * scale_of(r) * 390 / W:.2f} px at 390, under {FLOOR}')
    lob = tsv(E / 'record' / 'lobbyists.tsv')
    sq = [m for m in K if m['kind'] == 'square']
    if [m['value'] for m in sq] != [r['square'] for r in lob]:
        F.append('squares: not one for each row of record/lobbyists.tsv in its color')
    nred = sum(1 for r in lob if r['board_comment'] == 'yes')
    if not S['count.red'].startswith(f'{nred} ') or f'The {len(lob)} lobbyists' not in S['count.head']:
        F.append('count: the texts do not give the counts of record/lobbyists.tsv')
    ev = {r['event']: r for r in tsv(E / 'record' / 'events.tsv')}
    for m in K:
        if m['kind'] == 'dot':
            e = m['element_id'].split('.')[1]
            if m['value'].split(' ', 1)[1] != ev[e]['when']:
                F.append(f'dot {e}: not the date of record/events.tsv')
    ds = [qdate(m['value'].split(' ', 1)[1]) for m in K if m['kind'] == 'dot']
    if ds != sorted(ds):
        F.append('time line: the stops are not in date order')
    rep = tsv(E / 'record' / 'reports.tsv')
    for k, r in enumerate(rep, 1):
        y, mo, d = (int(x) for x in r['posted_eastern_date'].split('-'))
        want = f'{["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."][mo - 1]} {d}, {y}'
        if not S[f'doc{k}.label'].endswith('filed ' + want):
            F.append(f'doc{k}: the filing date is not the one record/reports.tsv gives')
    return F


def faults_of(m, S, K):
    F, k390 = [], 390 / W
    for t in m['texts']:
        if t['fs'] * k390 + 1e-6 < FLOOR:
            F.append(f'size {t["el"]}: {t["fs"] * k390:.2f} px at 390, under {FLOOR}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > W - MARGIN + 0.5 or L['y0'] < 14 or L['y1'] > H - 14:
                F.append(f'outside {t["el"]}')
    al = [(t['el'], dict(L, y0=L['y0'] + 0.2 * t['fs'], y1=L['y1'] - 0.03 * t['fs'])) for t in m['texts'] for L in t['lines']]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > 4:
                F.append(f'overlap {a} / {b}')
    boxes = [q for q in m['marks'] if q['tag'] == 'IMG' or q['cls'].startswith(('sq', 'dot'))]
    for a, L in al:
        for q in boxes:
            if min(L['x1'], q['x1']) - max(L['x0'], q['x0']) > 1 and min(L['y1'], q['y1']) - max(L['y0'], q['y0']) > 4:
                F.append(f'overlap {a} / mark {q["id"]}')
                break
    for t in m['texts']:
        if t['el'] == 'title' and len(t['lines']) > 3:
            F.append(f'lines title: {len(t["lines"])}')
        if t['el'] == 'foot' and len(t['lines']) > 4:
            F.append(f'lines foot: {len(t["lines"])}')
    F += [f'break inside "{s["text"]}" ({s["el"]})' for s in m['nb'] if s['parts'] != 1]
    got = {}
    for t in m['texts']:
        got.setdefault(t['el'], []).append(t['text'])
    for k in sorted(set(S) | set(got)):
        if got.get(k) != [S.get(k)]:
            F.append(f'read-back {k}: not its row of elements.tsv')
    want = {k['element_id']: k for k in K}
    have = {}
    for q in m['marks']:
        have.setdefault(q['id'], []).append(q)
    for k in sorted(set(want) | set(have)):
        if k.startswith('hl.'):
            continue
        n = len(have.get(k, []))
        if n != 1 or k not in want:
            F.append(f'marks {k}: drawn {n} times for {1 if k in want else 0} rows')
    C = crops()
    sizes, dots = set(), []
    nred_rows = sum(1 for k in K if k['kind'] == 'square' and k['value'] == 'red')
    nred_drawn = sum(1 for q in m['marks'] if q['cls'].startswith('sq') and q['color'] == rgb(RED))
    if nred_drawn != nred_rows:
        F.append(f'squares: {nred_drawn} drawn red for {nred_rows} rows with the board comment')
    for k, qs in have.items():
        if k.startswith('hl.'):
            cid, i = k.split('.')[1], int(k.split('.')[2])
            r = C[cid]
            kk = scale_of(r)
            hx, hy, hw, hh = [float(x) for x in r['highlights_x_y_w_h_page_px'].split(';')[i - 1].split(',')]
            q = qs[0]
            if len(qs) != 1 or q['crop'] is None or q['crop'][0] != cid or abs(q['x0'] - q['crop'][1] - hx * kk) > 0.6 or abs(q['y0'] - q['crop'][2] - hy * kk) > 0.6 or abs(q['w'] - hw * kk) > 0.6:
                F.append(f'highlight {k}: not at its place on {cid}')
            continue
        if k not in want or len(qs) != 1:
            continue
        q, e = qs[0], want[k]
        if e['kind'] == 'crop':
            cid = e['value']
            r = C[cid]
            src = q['src'] or ''
            got_sha = hashlib.sha256(base64.b64decode(src.split(',', 1)[1])).hexdigest() if src.startswith('data:image/png;base64,') else '-'
            if got_sha != r['png_sha256']:
                F.append(f'crop {cid}: the picture drawn is not the bytes of record/{r["png"]}')
            clip_w = float(r['clip_x_y_w_h_page_px'].split(',')[2])
            px = float(r['smallest_font_page_px']) * q['w'] / clip_w * k390
            if px + 1e-6 < FLOOR:
                F.append(f'crop {cid}: its letters {px:.2f} px at 390, under {FLOOR}')
            continue
        col = e['value'].split(' ')[0]
        if q['color'] != rgb(COL[col]):
            F.append(f'mark color {k}: {q["color"]} for {col}')
        if e['kind'] == 'square':
            sizes.add((round(q['w'], 1), round(q['h'], 1)))
        if e['kind'] == 'dot':
            dots.append(((q['x0'] + q['x1']) / 2, q['track']))
    hl_rows = sum(len(C[k['value']]['highlights_x_y_w_h_page_px'].split(';')) for k in K if k['kind'] == 'highlight')
    if sum(1 for q in m['marks'] if q['id'].startswith('hl.')) != hl_rows:
        F.append('highlights: not one for each line of the sentence')
    if len(sizes) > 1:
        F.append(f'mark size: {sorted(sizes)}')
    n = len(dots)
    for i, (x, tr) in enumerate(dots):
        if abs(x - (tr[0] + (i + 0.5) / n * tr[2])) > 0.6:
            F.append(f'dot {i + 1}: not at its stop of the time line')
    if m['page'] != [W, H]:
        F.append(f'page scrolls to {m["page"]}')
    return F


def draw(html, out, chrome, S, K, render=True, plant=''):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build: Playwright for Python is not installed')
        sys.exit(3)
    if not Path(chrome).exists():
        print(f'build: no browser at {chrome}')
        sys.exit(3)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        p = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        p.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:')) else r.abort())
        p.goto(Path(html).resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => true)')
        p.evaluate('Promise.all([...document.images].map(i => i.decode()))')
        if plant:
            p.evaluate('() => { ' + PLANT_JS[plant] + ' }')
            p.evaluate('Promise.all([...document.images].map(i => i.decode()))')
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, S, K)
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / W:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in m['texts'] if t['lines']]
        (out / 'layout.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if render:
            p.screenshot(path=str(out / ('figure.png' if not F else 'faulty.png')), full_page=False)
        b.close()
    return F, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    g = ap.add_mutually_exclusive_group()
    for o in ('--render', '--measure', '--html-only'):
        g.add_argument(o, action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=[''] + sorted(PLANT_JS))
    a = ap.parse_args()
    S, K = load()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build: {n} exists')
    F0 = static_faults(S, K)
    (out / 'figure.html').write_text(page(S, K), encoding='utf-8')
    if a.html_only:
        for f in F0:
            print('FAULT', f)
        print(f'build: wrote figure.html ({len(S)} texts, {len(K)} marks); no browser opened; {"FAIL" if F0 else "PASS"} on the record')
        return 1 if F0 else 0
    F, m = draw(out / 'figure.html', out, a.chrome, S, K, render=a.render and not F0, plant=a.plant)
    F = F0 + F
    for f in F:
        print('FAULT', f)
    small = min(t['fs'] for t in m['texts'])
    print(f'build: card {"FAIL" if F else "PASS"} ({len(m["texts"])} texts read back, {len(m["marks"])} marks; at 390 pixels wide the smallest text is {small * 390 / W:.2f} px'
          + ('; figure written)' if a.render and not F else ')'))
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())
