"""Draws the card from elements.tsv, record/recipients.tsv, record/post.tsv and post_crop.png: figure.html (the fonts and the crop written
into it), then opens it in Chrome through Playwright for Python and tests the layout; with --render it also writes figure.png (the page
of 1500 by 1875 at scale 2: 3000 by 3750 pixels) and layout.tsv (every text: size, place, lines).
The crop stands at full width with a translucent highlight over the whole conditional sentence (the boxes of record/post.tsv). Every
recipient has one row: name, party letter, chamber, bar, dollars; one scale for both columns, from zero to the largest recipient.
The red row is the largest total by the heading above the rows: gross dollars to the committees linked to that person.
Tests, at the size of a picture shown 390 pixels wide: the post's letters at least 13 px, the red number at least 33 px, the headline at
least 14 px, the line on the employer at least 9 px, the line on the rank at least 8 px, the foot at least 7.5 px, every other text at
least 7 px; no text outside the margin; no two texts overlapping; no text over the crop; no text cut by its box; the title at most
3 lines; the foot at most 6; no break inside a run of NOBREAK; every drawn text read back equal to its row of elements.tsv; every bar read
back at its record row's share of the one scale, red for the largest recipient and ink for the rest; the crop whole and undistorted, and
the highlight over the first and the last word of the sentence; at least 14 px of room between a name (with its mark) and the party.
--plant <name> plants a fault, each for its own test, which must then fail: small, margin, overlap, title_long, nobreak, text, bar,
barcolor, squash, highlight, sign, room, rank, foot.
--html-only writes figure.html and opens no browser; --measure tests and writes no picture.
Usage: python3 -I -B build/build.py --outdir <new folder> [--render | --measure | --html-only] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import re
import struct
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
W, H = 1500, 1875
MARGIN = 44
PAPER, INK, MUTED = '#f6f3ec', '#1c1d1b', '#4f524a'
RED, TINT, MARKER = '#c8102e', '#f6dede', '#ffe58a'
POST_FONT = 60      # the size of the post's letters in the saved picture of the embed, in its pixels


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def fonts():
    out = []
    for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')):
        b = b64encode((HERE / 'fonts' / n).read_bytes()).decode()
        out.append(f'@font-face{{font-family:"Card Inter";font-weight:{w};src:url(data:font/otf;base64,{b}) format("opentype");font-display:block}}')
    return '\n'.join(out)


NOBREAK = re.compile(r'\$[0-9][0-9,]*(?:\.[0-9]{2})?|(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}(?:, [0-9]{4})?'
                     r'|[0-9]+ members|[0-9]+ Republicans|[0-9]+ Democrats|[0-9]+ donors|Tao Lin|[0-9]+:[0-9]+ [AP]M')


def txt(s):
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


def load():
    S = {e['element_id']: e['text'] for e in tsv(E / 'elements.tsv') if e['kind'] == 'text'}
    P = {r['field']: r['value'] for r in tsv(E / 'record' / 'post.tsv')}
    return S, tsv(E / 'record' / 'recipients.tsv'), P


def parts(S, R, P, plant=''):
    """The pieces of the card: the post, the headline with the number, the rows."""
    t = lambda k, cls: f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k: f'<span data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    png = (E / 'post_crop.png').read_bytes()
    cw, ch = struct.unpack('>II', png[16:24])
    x0, y0, _, _ = (int(v) for v in P['crop_box'].split(','))
    boxes = [tuple(int(v) for v in b.split(',')) for b in P['highlight_boxes'].split(';')]
    if plant == 'highlight':    # the highlight starts after the condition
        boxes[0] = (700,) + boxes[0][1:]
    hl = ''.join(f'<i class="hl" data-hl="{i}" style="left:{(a - x0) / cw * 100:.4f}%;top:{(b - y0) / ch * 100:.4f}%;width:{(c - a) / cw * 100:.4f}%;'
                 f'height:{(d - b) / ch * 100:.4f}%"></i>' for i, (a, b, c, d) in enumerate(boxes, 1))
    post = (f'<div class="lab">{t("post.label", "lb")}{t("post.reply", "lr")}</div><div class="post"><img data-crop="1" alt="{escape(P["post_text"], quote=True)}" '
            f'src="data:image/png;base64,{b64encode(png).decode()}">{hl}</div>')
    head = (f'<div class="top"><div class="say">{t("title", "title")}{t("employer", "emp")}</div><div class="big">{t("big.num", "bn")}{t("big.label", "bl")}{t("big.dates", "bd")}{t("big.rank", "br")}</div></div>')
    top = float(R[0]['study_usd'])
    cols = []
    for c, rows in enumerate((R[:20], R[20:]), 1):
        h = [f'<div class="h"><span data-el="col.{c}.head">{txt(S[f"col.{c}.head"])}</span><span data-el="col.{c}.right">{txt(S[f"col.{c}.right"])}</span></div>']
        for r in rows:
            n = r['place']
            w = float(r['study_usd']) / top * 100
            if plant == 'bar' and n == '4':
                w += 6
            red = n == '1' or (plant == 'barcolor' and n == '2')
            role = f' <span class="role" data-el="r.{n}.role">{txt(S[f"r.{n}.role"])}</span>' if f'r.{n}.role' in S else ''
            if f'r.{n}.sign' in S and not (plant == 'sign' and r['recipient'] == 'Ted Lieu'):
                role += f' <span class="sign" data-el="r.{n}.sign">{txt(S[f"r.{n}.sign"])}</span>'
            h.append(f'<div class="row{" mark" if red else ""}"><div><span data-el="r.{n}.name">{txt(S[f"r.{n}.name"])}</span>{role}</div>'
                     f'<div data-el="r.{n}.pc">{txt(S[f"r.{n}.pc"])}</div><div class="line"><i data-bar="{n}" style="width:{w:.6f}%"></i></div>'
                     f'<div class="right" data-el="r.{n}.usd">{txt(S[f"r.{n}.usd"])}</div></div>')
        cols.append(f'<div class="col">{"".join(h)}</div>')
    return {'kicker': t('kicker', 'kicker'), 'post': post, 'head': head, 'rows': f'<div class="rows">{"".join(cols)}</div>',
            'end': f'<div>{t("parties.R", "par")}{t("parties.D", "par")}</div><div class="foot">{sp("foot.what")} {sp("foot.two")} {sp("foot.src")}</div>'}


CSS = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:{W}px;height:{H}px;padding:24px 48px 20px;display:flex;flex-direction:column;justify-content:space-between}}
.kicker{{font-size:36px;font-weight:800;color:{RED};line-height:1.1;letter-spacing:-.75px;white-space:nowrap}}
.lab{{display:flex;justify-content:space-between;align-items:baseline;font-size:27px;line-height:1.2;margin-bottom:9px}}
.lb{{font-weight:800}} .lr{{color:{MUTED};font-weight:700}}
.post{{position:relative;border:2px solid #cfd9de;background:#fff;line-height:0}}
.post img{{width:100%;display:block}}
.hl{{position:absolute;background:{MARKER};mix-blend-mode:multiply}}
.top{{display:flex;gap:26px;align-items:stretch}}
.say{{flex:1 1 auto;align-self:center}}
.title{{font-size:61px;font-weight:800;line-height:1.07;letter-spacing:-2px}}
.emp{{font-size:39px;font-weight:700;letter-spacing:-1.1px;line-height:1.15;margin-top:14px}}
.big{{flex:0 0 700px;background:{TINT};text-align:center;padding:5px 8px 10px}}
.bn{{font-size:128px;font-weight:800;color:{RED};letter-spacing:-5px;line-height:1}}
.bl{{font-size:34px;font-weight:800;letter-spacing:-.8px;line-height:1.1;margin-top:12px;text-wrap:balance}}
.bd{{font-size:29px;font-weight:700;letter-spacing:-.4px;line-height:1.12;margin-top:6px}}
.br{{font-size:34px;font-weight:800;color:{RED};letter-spacing:-.8px;line-height:1.1;margin-top:6px;text-wrap:balance}}
.rows{{display:grid;grid-template-columns:1fr 1fr;column-gap:30px;border-top:4px solid {INK};border-bottom:4px solid {INK}}}
.h{{display:flex;justify-content:space-between;background:{TINT};font-size:27px;font-weight:800;letter-spacing:-.5px;height:38px;align-items:center;padding:0 8px}}
.row{{display:grid;grid-template-columns:318px 126px 1fr 114px;column-gap:6px;align-items:center;height:30.4px;border-top:2px solid #d4cfc5;font-size:28px;font-weight:700;letter-spacing:-1px;line-height:1;white-space:nowrap}}
.right{{text-align:right;font-weight:800}} .mark{{color:{RED}}}
.role{{color:{MUTED};font-weight:400}} .sign{{color:{RED};font-weight:800}}
.line{{height:3px;background:#d9d5cb;position:relative}}
.line>i{{height:13px;top:-5px;position:absolute;left:0;background:currentColor}}
.par{{font-size:38px;font-weight:800;letter-spacing:-1.1px;line-height:1.12;white-space:nowrap}}
.foot{{font-size:32px;color:#33352f;line-height:1.15;letter-spacing:-.7px}}
.nb{{white-space:nowrap}}"""

PLANT_CSS = {'small': '[data-el="r.2.name"]{font-size:20px}', 'rank': '.br{font-size:27px}', 'foot': '.foot{font-size:26px}', 'overlap': '[data-el="big.label"]{margin-top:-60px}', 'title_long': '.title{font-size:170px}',
             'margin': '.kicker{margin-left:-60px}', 'squash': '.post img{height:300px}',
             'room': '.row{grid-template-columns:298px 126px 1fr 114px}'}


def page(S, R, P, plant=''):
    p = parts(S, R, P, plant)
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts()}\n{CSS}\n{PLANT_CSS.get(plant, "")}\n</style></head><body><div class="wrap">\n'
            f'{p["kicker"]}\n<div>{p["post"]}</div>\n{p["head"]}\n{p["rows"]}\n{p["end"]}\n</div></body></html>')


MEASURE_JS = r"""() => {
  const out = {texts: [], bars: [], nb: [], hl: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const L = [];
    for (const q of r.getClientRects()) { if (q.width < 0.5 || q.height < 0.5) continue;
      const hit = L.find(a => Math.abs((a.y0 + a.y1) / 2 - (q.top + q.bottom) / 2) < q.height * 0.4);
      if (hit) { hit.x0 = Math.min(hit.x0, q.left); hit.x1 = Math.max(hit.x1, q.right); hit.y0 = Math.min(hit.y0, q.top); hit.y1 = Math.max(hit.y1, q.bottom); }
      else L.push({x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}); }
    const c = (el.matches('.row>div') ? el : el.parentElement).getBoundingClientRect();
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), lines: L, text: el.textContent, box: [c.left, c.right]});
  }
  for (const s of document.querySelectorAll('.nb')) out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el,
    parts: [...s.getClientRects()].filter(q => q.width > 0.5).length});
  for (const b of document.querySelectorAll('[data-bar]')) { const q = b.getBoundingClientRect(), t = b.parentElement.getBoundingClientRect();
    out.bars.push({id: b.dataset.bar, w: q.width, x: q.left, track: t.width, tx: t.left, color: getComputedStyle(b).backgroundColor}); }
  const im = document.querySelector('[data-crop]'), q = im.getBoundingClientRect();
  out.crop = {x: q.left, y: q.top, w: q.width, h: q.height, nw: im.naturalWidth, nh: im.naturalHeight, done: im.complete};
  for (const h of document.querySelectorAll('[data-hl]')) { const g = h.getBoundingClientRect(); out.hl.push([g.left, g.top, g.right, g.bottom]); }
  return out;
}"""


FLOOR = {'title': 14, 'employer': 9, 'big.rank': 8, 'foot': 7.5}      # the least size of these texts, in pixels of a picture 390 wide


def rgb(h):
    return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def faults_of(m, S, R, P, size=(W, H), margin=MARGIN, mins=(13, 33, 7), title_lines=3, foot_lines=6):
    F, at = [], 390 / size[0]
    for t in m['texts']:
        floor = mins[1] if t['el'] == 'big.num' else FLOOR.get(t['el'], FLOOR.get(t['el'].split('.')[0], mins[2]))
        if t['fs'] * at + 1e-6 < floor:
            F.append(f'size {t["el"]}: {t["fs"] * at:.2f} px at 390, under {floor}')
        for L in t['lines']:
            if L['x0'] < margin - 0.5 or L['x1'] > size[0] - margin + 0.5 or L['y0'] < 14 or L['y1'] > size[1] - 14:
                F.append(f'outside {t["el"]}')
            if L['x1'] > t['box'][1] + 1.5 or L['x0'] < t['box'][0] - 1.5:
                F.append(f'cut {t["el"]}: wider than its box')
    c = m['crop']
    al = [(t['el'], L) for t in m['texts'] for L in t['lines']] + [('the crop', {'x0': c['x'], 'x1': c['x'] + c['w'], 'y0': c['y'], 'y1': c['y'] + c['h']})]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > (9 if a[:2] == b[:2] == 'r.' else 4):
                F.append(f'overlap {a} / {b}')
    n = {t['el']: len(t['lines']) for t in m['texts']}
    if n['title'] > title_lines:
        F.append(f'lines title: {n["title"]}')
    foot = len({round(L['y0']) for t in m['texts'] if t['el'].startswith('foot.') for L in t['lines']})
    if foot > foot_lines:
        F.append(f'lines foot: {foot}')
    for r in R:
        own = [t for t in m['texts'] if t['el'].startswith(f'r.{r["place"]}.')]
        right = max(L['x1'] for t in own if t['el'].endswith(('.name', '.role', '.sign')) for L in t['lines'])
        room = min(L['x0'] for t in own if t['el'].endswith('.pc') for L in t['lines']) - right
        if room < 14:
            F.append(f'room {r["place"]}: {room:.1f} px between the name and the party')
    F += [f'break inside "{s["text"]}" ({s["el"]})' for s in m['nb'] if s['parts'] != 1]
    got = {t['el']: t['text'] for t in m['texts']}
    F += [f'read-back {k}: not its row of elements.tsv' for k in sorted(set(S) | set(got)) if S.get(k) != got.get(k)]
    top = float(R[0]['study_usd'])
    if [b['id'] for b in m['bars']] != [r['place'] for r in R]:
        F.append('bar: not one for each recipient, in order')
    for b, r in zip(m['bars'], R):
        if abs(b['w'] - float(r['study_usd']) / top * b['track']) > 0.6 or abs(b['x'] - b['tx']) > 0.6 or abs(b['track'] - m['bars'][0]['track']) > 0.6:
            F.append(f'bar {b["id"]}: {b["w"]:.1f} px is not its share of the one scale')
        if b['color'] != rgb(RED if r['place'] == '1' else INK):
            F.append(f'barcolor {b["id"]}: {b["color"]}')
    k = c['w'] / c['nw']
    if not c['done'] or abs(c['h'] - c['nh'] * k) > 1:
        F.append('squash: the crop is not drawn at its own shape')
    if POST_FONT * k * at < mins[0]:
        F.append(f'size of the post: {POST_FONT * k * at:.2f} px at 390, under {mins[0]}')
    x0, y0 = (int(v) for v in P['crop_box'].split(',')[:2])
    words = [tuple(int(v) for v in b.split(',')) for b in P['first_and_last_word_boxes'].split(';')]
    for q, h in zip(words, (m['hl'][0], m['hl'][-1])):
        a = [c['x'] + (q[0] - x0) * k, c['y'] + (q[1] - y0) * k, c['x'] + (q[2] - x0) * k, c['y'] + (q[3] - y0) * k]
        if h[0] > a[0] + 0.5 or h[1] > a[1] + 0.5 or h[2] < a[2] - 0.5 or h[3] < a[3] - 0.5:
            F.append('highlight: does not cover the sentence from its first word to its last')
    if m['page'] != list(size):
        F.append(f'page scrolls to {m["page"]}')
    return F


def draw(html, out, chrome, S, R, P, size=(W, H), render=True, plant='', **kw):
    """Opens the page, tests it, writes layout.tsv and, with render and no fault, the picture. Returns the faults and the measures."""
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
        p = b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=2)
        p.goto(Path(html).resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => document.querySelector("[data-crop]").decode()).then(() => true)')
        if plant == 'text':
            p.evaluate("() => { document.querySelector('[data-el=\"r.7.usd\"]').textContent = '$8,600'; }")
        if plant == 'nobreak':
            p.evaluate("() => { const s = document.querySelector('[data-el=\"parties.R\"] .nb'), t = s.textContent; s.textContent = ''; s.append(t.slice(0, 3), document.createElement('br'), t.slice(3)); }")
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, S, R, P, size, **kw)
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / size[0]:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in m['texts']]
        (out / 'layout.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if render and not F:
            p.screenshot(path=str(out / 'figure.png'), full_page=False)
        b.close()
    return F, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    g = ap.add_mutually_exclusive_group()
    for o in ('--render', '--measure', '--html-only'):
        g.add_argument(o, action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='')
    a = ap.parse_args()
    S, R, P = load()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in ('figure.html', 'figure.png', 'layout.tsv'):
        if (out / n).exists():
            sys.exit(f'build: {n} exists')
    (out / 'figure.html').write_text(page(S, R, P, a.plant), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure.html ({len(S)} texts, {len(R)} bars); no browser opened')
        return 0
    F, m = draw(out / 'figure.html', out, a.chrome, S, R, P, render=a.render, plant=a.plant)
    for f in F:
        print('FAULT', f)
    k = m['crop']['w'] / m['crop']['nw']
    num = [t['fs'] for t in m['texts'] if t['el'] == 'big.num'][0]
    small = min(t['fs'] for t in m['texts'])
    print(f'build: {"FAIL" if F else "PASS"} ({len(m["texts"])} texts read back, {len(m["bars"])} bars on one scale; at 390 pixels wide the post\'s letters are '
          f'{POST_FONT * k * 390 / W:.1f} px, the red number {num * 390 / W:.1f} px, the smallest text {small * 390 / W:.2f} px'
          + ('; figure.png written)' if a.render and not F else ')'))
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())
