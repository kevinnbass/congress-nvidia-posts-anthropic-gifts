"""Draws one of the four cards from elements.tsv: figure_<n>.html (the fonts and, on card 4, the crops written into it), then opens it in Chrome
through Playwright for Python and tests the layout; with --render it also writes figure_<n>.png (the page at scale 2: 3000 by 3000 pixels, card 4
3000 by 4000) and layout_<n>.tsv. Every text and every mark of the card is a row of elements.tsv; the page draws each once and the test reads each back.
Tests, at the size of a picture shown 390 pixels wide: every text at least 9 px, and the letters of every crop at least 9 px; no text outside the margin;
no two texts overlapping; no text wider than its box; at least 60 pixels of the picture between any letter and any rule; the title at most 3 lines,
the line of what is counted at most 3, the foot at most 3 (card 4: 4); no break inside a date, a count or a sum; every text read back equal to its row
of elements.tsv, and no text drawn that has no row; every mark read back: one for each row, none more, in its group, in its color, squares of one size,
each dot at its date on its axis, each bar at its share of its track; the tracks of one card one width and one left edge (one scale), to one pixel of
the picture; each crop the bytes of its png in record/crops (by sha256) and each highlight at its place on its crop.
--plant <name> plants a fault, which its own test must then refuse: small, margin, overlap, title_long, rule, text, extra_text, mark_more, mark_less,
wrong_block, mark_color, mark_size, dot, bar, track_short, two_scales (card 2: the AnthroPAC bar drawn on its own scale), crop_swap (card 4: a crop
that is not the bytes of its saved original's render), crop_small (card 4: a crop shown too small to read), highlight_off (card 4).
Usage: python3 -I -B build/build.py --card <1-4> --outdir <folder> [--render | --measure | --html-only] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import base64
import datetime as dt
import hashlib
import re
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
W = 1500
HEIGHT = {4: 2100}
MARGIN = 44
CLEAR = 30
PAPER, INK, MUTED, GREY = '#f6f3ec', '#1c1d1b', '#4f524a', '#cdc7ba'
RED, TINT = '#c8102e', '#f6dede'
COL = {'red': RED, 'ink': INK, 'grey': GREY}
AXIS4 = ('2025-09-01', '2026-12-01')
COLS1 = {'G1': 7, 'G2': 4, 'G3': 4, 'G4': 4}
SQ1, GAP1, BGAP1 = 56, 6, 72
COLS3, SQ3 = 14, 52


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


NOBREAK = re.compile(r'FEC-[0-9]+|(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? (?:[0-9]{4}|[0-9]{1,2}(?![0-9])(?:, [0-9]{4})?)|[0-9]+ of (?:the )?[0-9]+|\$[0-9][0-9,]*(?: million)?|[0-9]+ days|[0-9]+ to [0-9]+')


def txt(s):
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


def load(card):
    rows = [e for e in tsv(E / 'elements.tsv') if e['card'] == str(card)]
    return {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}, [e for e in rows if e['kind'] != 'text']


def frac_date(d):
    a, b = (dt.date.fromisoformat(x).toordinal() for x in AXIS4)
    return (dt.date.fromisoformat(d).toordinal() - a) / (b - a) * 100


def at(value):
    c, x = value.split(' ')[:2]
    return c, (frac_date(x) if '-' in x else float(x))


def crops():
    return {r['crop']: r for r in tsv(E / 'record' / 'crops' / 'crops.tsv')}


def page(card, S, K):
    t = lambda k, cls='': f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k, cls='': f'<span class="{cls}" data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    c = f'c{card}.'
    marks = {m['element_id']: m for m in K}

    def squares(group, cls):
        ms = [m for m in K if m['element_id'].startswith(f'{c}{group}.')]
        return f'<div class="grid {cls}" data-group="{group}">' + ''.join(f'<i data-mk="{m["element_id"]}" class="{m["value"]}"></i>' for m in ms) + '</div>'
    if card == 1:
        blocks = ''.join(f'<div class="b1" style="width:{COLS1[g] * (SQ1 + GAP1) - GAP1}px">{t(c + g + ".n", "n1" + (" red" if g != "G4" else ""))}'
                         f'<div class="sqw" style="height:{6 * (SQ1 + GAP1) - GAP1}px">{squares(g, "sq1")}</div>{t(c + g + ".label", "l1")}</div>' for g in COLS1)
        x1 = COLS1['G1'] * (SQ1 + GAP1) - GAP1 + BGAP1 / 2
        x2 = x1 + BGAP1 / 2 + COLS1['G2'] * (SQ1 + GAP1) - GAP1 + BGAP1 / 2
        body = (f'<div class="draw1"><div class="dl1"><div class="dlab r" style="right:{W - 112 - x1 + CLEAR + 4}px">{sp(c + "reg", "red b")}</div>'
                f'<div class="dlab" style="left:{x2 + CLEAR + 4}px">{sp(c + "d1", "red b")}</div></div>'
                f'<div class="bl1">{blocks}<i class="rule1" data-rule="reg" style="left:{x1 - 2}px"></i><i class="rule1" data-rule="d1" style="left:{x2 - 2}px"></i></div></div>')
    elif card == 2:
        def bar(k):
            col, w = at(marks[c + k]['value'])
            return f'<div class="track2" data-track="x"><i data-mk="{c}{k}" class="bar {col}" style="width:{w:.4f}%"></i></div>'
        axis = ''.join(f'<span class="ax2{" first" if x == 0 else (" last" if x == 4 else "")}" data-el="{c}axis.{x}" style="{"right:0" if x == 4 else f"left:{25 * x}%"}">'
                       f'{escape(S[c + "axis." + str(x)])}</span>' for x in range(5))
        body = (f'<div class="draw2"><div class="b2"><div class="v2">{t(c + "bar1.val", "big2")}{t(c + "bar1.label", "lab2")}</div>{bar("bar1")}</div>'
                f'<div class="b2"><div class="v2">{t(c + "bar2.val", "big2 red")}<div class="lab2w">{t(c + "bar2.label", "lab2")}{t(c + "bar2.note", "note2")}</div></div>{bar("bar2")}'
                f'<div class="axis2" data-box="1">{axis}</div></div></div>')
    elif card == 3:
        blk = ''.join(f'<div class="b3">{t(c + g + ".label", "l3")}{squares(g, "sq3")}</div>' for g in 'ABC')
        body = (f'<div class="draw3"><div class="left3">{blk}</div><div class="right3 pink">{t(c + "big", "big3 red")}{t(c + "note", "note3")}</div></div>')
    elif card == 4:
        C = crops()

        def crop(cid):
            r = C[cid]
            x, y, w, h = map(float, r['clip_x_y_w_h_page_px'].split(','))
            k = float(r['render_scale']) / 2
            b = base64.b64encode((E / 'record' / r['png']).read_bytes()).decode()
            hs = ''.join(f'<i class="hl" data-mk="{c}hl.{cid}.{i}" style="left:{q[0] * k:.2f}px;top:{q[1] * k:.2f}px;width:{q[2] * k:.2f}px;height:{q[3] * k:.2f}px"></i>'
                         for i, q in enumerate([list(map(float, z.split(','))) for z in r['highlights_x_y_w_h_page_px'].split(';')], 1))
            return (f'<div class="cw" data-crop="{cid}" style="width:{w * k:.2f}px;height:{h * k:.2f}px"><img data-mk="{c}crop.{cid}" alt="" '
                    f'style="width:{w * k:.2f}px;height:{h * k:.2f}px" src="data:image/png;base64,{b}">{hs}</div>')
        rows = []
        n = len([k for k in S if k.endswith('.name')])
        for i in range(1, n + 1):
            r = f'{c}r{i}'
            _, a = at(marks[r + '.gift']['value'])
            seg = f'<i data-mk="{r}.gift" class="dot red" style="left:{a:.4f}%"></i>'
            if r + '.pac' in marks:
                _, b = at(marks[r + '.pac']['value'])
                seg = f'<i class="fl" style="left:{a:.4f}%;width:{b - a:.4f}%"></i>' + seg + f'<i data-mk="{r}.pac" class="dot sqd ink" style="left:{b:.4f}%"></i>'
            rows.append(f'<div class="fr">{t(r + ".name", "fn")}{t(r + ".usd", "fu")}<div class="ft" data-track="x">{seg}</div>{t(r + ".days", "fd" + (" grey4" if r + ".pac" not in marks else ""))}</div>')
        ax = ''.join(f'<span class="ax4" data-el="{c}axis.{d}" style="left:{frac_date(d):.4f}%">{escape(S[c + "axis." + d])}</span>'
                     for d in ('2025-10-01', '2026-04-01', '2026-10-01'))
        body = (f'<div class="draw4"><div class="docs"><div class="dcol">{t(c + "doc1.label", "dlab4")}{crop("form1_officers")}</div>'
                f'<div class="dcol">{t(c + "doc2.label", "dlab4")}{crop("lda_registrant")}{crop("lda_period")}{crop("lda_lobbyists")}{t(c + "nomiddle", "nm4")}</div></div>'
                f'<div class="flow">{t(c + "flow.head", "fh")}{"".join(rows)}<div class="fr axr" data-box="1"><div class="fn"></div><div class="fu"></div><div class="ft">{ax}</div><div class="fd"></div></div>'
                f'{t(c + "total", "tot4")}</div></div>')
    head = f'<div>{t(c + "kicker", "kicker")}{t(c + "title", "title" + (" long" if len(S[c + "title"]) > 75 else ""))}</div>'
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts()}\n{CSS.replace("@H@", str(HEIGHT.get(card, W)))}\n</style></head><body><div class="wrap">\n'
            f'{head}\n{body}\n<div>{t(c + "counted", "counted")}<div class="foot" data-box="1">{sp(c + "foot")}</div></div>\n</div></body></html>')


CSS = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:@H@px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:{W}px;height:@H@px;padding:34px 56px 30px;display:flex;flex-direction:column;justify-content:space-between}}
.kicker{{font-size:40px;font-weight:800;color:{RED};line-height:1.1;letter-spacing:-.5px}}
.title{{font-size:74px;font-weight:800;line-height:1.04;letter-spacing:-2.2px;margin-top:10px;text-wrap:balance}}
.title.long{{font-size:63px;letter-spacing:-1.6px}}
.counted{{font-size:38px;font-weight:700;line-height:1.16;letter-spacing:-.6px}}
.foot{{font-size:35px;color:#33352f;line-height:1.17;letter-spacing:-.5px;margin-top:14px}}
.nb{{white-space:nowrap}}
.red{{color:{RED}}} .b{{font-weight:800}}
i.red{{background:{RED}}} i.ink{{background:{INK}}} i.grey{{background:{GREY}}}
.draw1{{position:relative}}
.dl1{{position:relative;height:96px}}
.dlab{{position:absolute;top:0;width:520px;font-size:38px;line-height:1.15;letter-spacing:-.5px}} .dlab.r{{text-align:right}}
.bl1{{position:relative;display:flex;gap:{BGAP1}px;padding-top:{CLEAR + 6}px}}
.rule1{{position:absolute;top:0;bottom:0;width:4px;background:{RED};display:block}}
.n1{{font-size:150px;font-weight:800;letter-spacing:-6px;line-height:1;margin-bottom:14px}}
.grid.sq1{{display:grid;grid-template-columns:repeat(auto-fill,{SQ1}px);gap:{GAP1}px;align-content:start}}
.grid i{{display:block}}
.grid.sq1 i{{width:{SQ1}px;height:{SQ1}px}}
.l1{{font-size:38px;font-weight:700;line-height:1.15;letter-spacing:-.6px;margin-top:16px}}
.draw2{{display:flex;flex-direction:column;gap:90px}}
.v2{{display:flex;align-items:baseline;gap:30px;margin-bottom:18px}}
.big2{{font-size:120px;font-weight:800;letter-spacing:-5px;line-height:1;white-space:nowrap}}
.lab2w{{display:flex;flex-direction:column}}
.lab2{{font-size:42px;font-weight:800;letter-spacing:-1px;line-height:1.12}}
.note2{{font-size:38px;color:{MUTED};letter-spacing:-.5px;margin-top:4px}}
.track2{{position:relative;width:100%;height:150px;background:{GREY}}}
.bar{{position:absolute;left:0;top:0;bottom:0;display:block}}
.axis2{{position:relative;height:56px;margin-top:12px}}
.ax2{{position:absolute;top:0;transform:translateX(-50%);font-size:36px;color:{MUTED};white-space:nowrap}} .ax2.first{{transform:none}} .ax2.last{{transform:none}}
.draw3{{display:flex;gap:40px;align-items:stretch}}
.left3{{flex:0 0 {COLS3 * (SQ3 + 6) - 6}px}}
.b3+.b3{{margin-top:40px}}
.l3{{font-size:40px;font-weight:800;letter-spacing:-.8px;line-height:1.14;margin-bottom:14px}}
.grid.sq3{{display:grid;grid-template-columns:repeat({COLS3},{SQ3}px);gap:6px}}
.grid.sq3 i{{width:{SQ3}px;height:{SQ3}px}}
.right3{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center;padding:30px 34px}}
.pink{{background:{TINT}}}
.big3{{font-size:124px;font-weight:800;letter-spacing:-5px;line-height:1;white-space:nowrap}}
.note3{{font-size:42px;font-weight:700;letter-spacing:-.8px;line-height:1.16;margin-top:28px}}
.draw4{{display:flex;flex-direction:column;gap:40px;margin-top:20px}}
.docs{{display:flex;gap:40px;justify-content:space-between}}
.dcol{{display:flex;flex-direction:column;gap:14px}}
.dlab4{{font-size:36px;font-weight:800;letter-spacing:-.6px;line-height:1.14;max-width:840px}}
.dcol:first-child .dlab4{{max-width:500px}}
.cw{{position:relative;outline:3px solid {GREY};background:#fff}}
.cw img{{display:block}}
.hl{{position:absolute;display:block;background:rgba(200,16,46,.24);mix-blend-mode:multiply}}
.nm4{{font-size:40px;font-weight:800;color:{RED};letter-spacing:-.6px;line-height:1.14;max-width:840px;margin-top:10px}}
.fh{{font-size:38px;font-weight:800;letter-spacing:-.6px;line-height:1.14;margin-bottom:10px}}
.fr{{display:flex;align-items:center;height:60px}}
.fn{{flex:0 0 340px;font-size:35px;font-weight:700;letter-spacing:-.6px;white-space:nowrap}}
.fu{{flex:0 0 160px;font-size:35px;letter-spacing:-.5px;white-space:nowrap;text-align:right;padding-right:44px}}
.ft{{position:relative;flex:1 1 auto;min-width:0;height:100%}}
.fd{{flex:0 0 210px;font-size:35px;font-weight:700;letter-spacing:-.6px;text-align:right;white-space:nowrap}} .fd.grey4{{color:{MUTED};font-weight:400}}
.dot{{position:absolute;top:50%;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;display:block}}
.dot.sqd{{border-radius:0}}
.fl{{position:absolute;top:50%;height:5px;margin-top:-2.5px;background:#8f8a7f;display:block}}
.axr{{height:46px}} .ax4{{position:absolute;top:2px;transform:translateX(-50%);font-size:35px;color:{MUTED};white-space:nowrap}}
.tot4{{font-size:40px;font-weight:800;letter-spacing:-.7px;line-height:1.14;margin-top:14px}}"""

PLANT_JS = {
    'small': "document.querySelector('.counted').style.fontSize = '24px'",
    'margin': "document.querySelector('.kicker').style.marginLeft = '-60px'",
    'overlap': "document.querySelector('.foot').style.marginTop = '-60px'",
    'title_long': "document.querySelector('.title').style.fontSize = '130px'",
    'rule': "const r = document.createElement('i'); r.dataset.rule = 'planted'; r.style.cssText = 'position:absolute;display:block;height:3px;background:#000;left:60px;right:60px;top:' + (document.querySelector('.title').getBoundingClientRect().bottom + 6) + 'px'; document.body.append(r)",
    'text': "const e = [...document.querySelectorAll('[data-el]')].find(e => /[0-9]/.test(e.textContent)); e.replaceChildren(e.textContent.replace(/[0-9]/, d => String((+d + 1) % 10)))",
    'extra_text': "const e = document.querySelector('.counted').cloneNode(true); e.dataset.el = e.dataset.el + '.x'; document.querySelector('.counted').after(e)",
    'mark_more': "const m = document.querySelector('[data-mk]'); m.after(m.cloneNode(true))",
    'mark_less': "const m = [...document.querySelectorAll('[data-mk]')].pop(); m.remove()",
    'wrong_block': "const gs = document.querySelectorAll('[data-group]'); gs[0].append(gs[1].querySelector('[data-mk]'))",
    'mark_color': "const m = [...document.querySelectorAll('i[data-mk]:not(.hl)')].pop(); m.className = m.className.includes('red') ? m.className.replace('red', 'ink') : m.className.replace(/grey|ink/, 'red')",
    'mark_size': "const ms = document.querySelectorAll('[data-group] [data-mk]'); ms[ms.length >> 1].style.width = '40px'",
    'dot': "const d = document.querySelector('[data-mk].dot'); d.style.left = (parseFloat(d.style.left) + 3) + '%'",
    'bar': "const b = document.querySelector('[data-mk].bar'); b.style.width = (parseFloat(b.style.width) + 3) + '%'",
    'track_short': "const t = document.querySelectorAll('[data-track]'), e = t[t.length - 1], r = e.getBoundingClientRect(); e.style.flex = '0 0 ' + (r.width * 0.87) + 'px'; e.style.width = (r.width * 0.87) + 'px'",
    'two_scales': "const t = document.querySelector('[data-track]'), b = t.querySelector('.bar'); t.style.width = (t.getBoundingClientRect().width * 0.054) + 'px'; b.style.width = '100%'",
    'crop_swap': "const im = document.querySelectorAll('.cw img'); im[0].src = im[1].src",
    'crop_small': "const w = document.querySelector('.cw'), im = w.querySelector('img'); for (const e of [w, im]) { e.style.width = (parseFloat(e.style.width) * 0.6) + 'px'; e.style.height = (parseFloat(e.style.height) * 0.6) + 'px'; }",
    'highlight_off': "const h = document.querySelector('.hl'); h.style.top = (parseFloat(h.style.top) + 40) + 'px'",
}
PLANTS = {'small': 'all', 'margin': 'all', 'overlap': 'all', 'title_long': 'all', 'rule': 'all', 'text': 'all', 'extra_text': 'all', 'mark_more': 'all', 'mark_less': 'all',
          'wrong_block': (1, 3), 'mark_color': 'all', 'mark_size': (1, 3), 'dot': (4,), 'bar': (2,), 'track_short': (2, 4), 'two_scales': (2,),
          'crop_swap': (4,), 'crop_small': (4,), 'highlight_off': (4,)}

MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], marks: [], rules: [], crops: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
  for (const el of document.querySelectorAll('[data-el]')) {
    const r = document.createRange(); r.selectNodeContents(el);
    const L = [];
    for (const q of r.getClientRects()) { if (q.width < 0.5 || q.height < 0.5) continue;
      const hit = L.find(a => Math.abs((a.y0 + a.y1) / 2 - (q.top + q.bottom) / 2) < q.height * 0.4);
      if (hit) { hit.x0 = Math.min(hit.x0, q.left); hit.x1 = Math.max(hit.x1, q.right); hit.y0 = Math.min(hit.y0, q.top); hit.y1 = Math.max(hit.y1, q.bottom); }
      else L.push({x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}); }
    const c = (el.closest('[data-box]') || el.parentElement).getBoundingClientRect();
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), lines: L, text: el.textContent, box: [c.left, c.right]});
  }
  for (const s of document.querySelectorAll('.nb')) out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el,
    parts: [...s.getClientRects()].filter(q => q.width > 0.5).length});
  for (const m of document.querySelectorAll('[data-mk]')) { const q = m.getBoundingClientRect(), g = m.closest('[data-group]'), tr = m.closest('[data-track]'), cw = m.closest('[data-crop]');
    const t = tr ? tr.getBoundingClientRect() : null, cs = getComputedStyle(m);
    out.marks.push({id: m.dataset.mk, group: g ? g.dataset.group : null, color: cs.backgroundColor, w: q.width, h: q.height, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom,
      track: t ? [t.left, t.top, t.width, t.height, tr.dataset.track] : null, cls: m.className, tag: m.tagName,
      crop: cw ? [cw.dataset.crop, cw.getBoundingClientRect().left, cw.getBoundingClientRect().top] : null, src: m.tagName === 'IMG' ? m.src : null}); }
  for (const r of document.querySelectorAll('[data-rule]')) { const q = r.getBoundingClientRect(); out.rules.push({id: r.dataset.rule, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}); }
  return out;
}"""

FLOOR = 9


def rgb(h):
    return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def dist(a, b):
    dx = max(0, max(a['x0'], b['x0']) - min(a['x1'], b['x1']))
    dy = max(0, max(a['y0'], b['y0']) - min(a['y1'], b['y1']))
    return (dx * dx + dy * dy) ** .5


def faults_of(card, m, S, K):
    size = (W, HEIGHT.get(card, W))
    LINES = {'title': 3, 'counted': 3, 'foot': 4 if card == 4 else 3}
    F, k390 = [], 390 / size[0]
    for t in m['texts']:
        if t['fs'] * k390 + 1e-6 < FLOOR:
            F.append(f'size {t["el"]}: {t["fs"] * k390:.2f} px at 390, under {FLOOR}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > size[0] - MARGIN + 0.5 or L['y0'] < 14 or L['y1'] > size[1] - 14:
                F.append(f'outside {t["el"]}')
            if L['x1'] > t['box'][1] + 1.5 or L['x0'] < t['box'][0] - 1.5:
                F.append(f'cut {t["el"]}: wider than its box')
    al = [(t['el'], dict(L, y0=L['y0'] + 0.2 * t['fs'], y1=L['y1'] - 0.03 * t['fs'])) for t in m['texts'] for L in t['lines']]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > 4:
                F.append(f'overlap {a} / {b}')
    # texts must not sit on a crop or a mark
    boxes = [q for q in m['marks'] if q['tag'] == 'IMG' or (q['crop'] is None and q['id'] in {k['element_id'] for k in K})]
    for a, L in al:
        for q in boxes:
            if min(L['x1'], q['x1']) - max(L['x0'], q['x0']) > 1 and min(L['y1'], q['y1']) - max(L['y0'], q['y0']) > 4:
                F.append(f'overlap {a} / mark {q["id"]}')
                break
    for r in m['rules']:
        for a, L in al:
            if dist(r, L) < CLEAR - 0.5:
                F.append(f'rule {r["id"]}: {dist(r, L):.1f} px from {a} on the page, under {CLEAR}')
    for t in m['texts']:
        part = t['el'].split('.', 1)[1]
        if part in LINES and len(t['lines']) > LINES[part]:
            F.append(f'lines {part}: {len(t["lines"])}')
    F += [f'break inside "{s["text"]}" ({s["el"]})' for s in m['nb'] if s['parts'] != 1]
    got = {t['el']: t['text'] for t in m['texts']}
    F += [f'read-back {k}: not its row of elements.tsv' for k in sorted(set(S) | set(got)) if S.get(k) != got.get(k)]
    want = {k['element_id']: k for k in K}
    have = {}
    for q in m['marks']:
        have.setdefault(q['id'], []).append(q)
    for k in sorted(set(want) | set(have)):
        n = len(have.get(k, []))
        if n != 1 or k not in want:
            F.append(f'marks {k}: drawn {n} times for {1 if k in want else 0} rows')
    sq = {}
    C = crops() if card == 4 else {}
    for k, qs in have.items():
        if k not in want or len(qs) != 1:
            continue
        q, e = qs[0], want[k]
        if e['kind'] == 'crop':
            cid = k.split('.', 2)[2]
            r = C[cid]
            src = q['src'] or ''
            got_sha = hashlib.sha256(base64.b64decode(src.split(',', 1)[1])).hexdigest() if src.startswith('data:image/png;base64,') else '-'
            file_sha = hashlib.sha256((E / 'record' / r['png']).read_bytes()).hexdigest()
            if not (got_sha == e['value'] == r['png_sha256'] == file_sha):
                F.append(f'crop {cid}: the picture drawn is not the bytes of record/{r["png"]}')
            clip_w = float(r['clip_x_y_w_h_page_px'].split(',')[2])
            px = float(r['smallest_font_page_px']) * q['w'] / clip_w * k390
            if px + 1e-6 < FLOOR:
                F.append(f'crop {cid}: its letters {px:.2f} px at 390, under {FLOOR}')
            continue
        if e['kind'] == 'highlight':
            _, cid, i = e['value'].split(' ')
            r = C[cid]
            kk = float(r['render_scale']) / 2
            hx, hy, hw, hh = [float(x) for x in r['highlights_x_y_w_h_page_px'].split(';')[int(i) - 1].split(',')]
            if q['crop'] is None or q['crop'][0] != cid or abs(q['x0'] - q['crop'][1] - hx * kk) > 0.6 or abs(q['y0'] - q['crop'][2] - hy * kk) > 0.6 or abs(q['w'] - hw * kk) > 0.6:
                F.append(f'highlight {k}: not at its place on {cid}')
            continue
        col, val = at(e['value']) if ' ' in e['value'] else (e['value'], None)
        if q['color'] != rgb(COL[col]):
            F.append(f'mark color {k}: {q["color"]} for {col}')
        if e['kind'] == 'square':
            sq.setdefault(card, set()).add((round(q['w'], 1), round(q['h'], 1)))
            if q['group'] != k.split('.')[1]:
                F.append(f'group {k}: drawn in {q["group"]}')
        elif e['kind'] == 'dot':
            x0, y0, w0, h0, ax = q['track']
            if abs((q['x0'] + q['x1']) / 2 - (x0 + val / 100 * w0)) > 0.6:
                F.append(f'dot {k}: not at {e["value"]}')
        elif e['kind'] == 'bar':
            x0, y0, w0, h0, ax = q['track']
            g_ = (q['x1'] - q['x0']) / w0 * 100
            if abs(g_ - val) > 0.15 or abs(q['x0'] - x0) > 0.6:
                F.append(f'bar {k}: {g_:.2f}% of its track for {val:.2f}%')
    tr = [(q['id'], q['track']) for q in m['marks'] if q['track'] and q['id'] in want]
    if tr:
        ws = sorted({round(T[2], 1) for _, T in tr})
        ls = sorted({round(T[0], 1) for _, T in tr})
        if max(T[2] for _, T in tr) - min(T[2] for _, T in tr) > 0.5 or max(T[0] for _, T in tr) - min(T[0] for _, T in tr) > 0.5:
            F.append(f'track: widths {ws}, left edges {ls} on one card: not one scale')
        if card == 2:   # one scale in dollars: page pixels per dollar the same for both bars
            per = [((q['x1'] - q['x0']) / float(at(want[q['id']]['value'])[1])) for q in m['marks'] if q['id'] in want and want[q['id']]['kind'] == 'bar']
            if max(per) - min(per) > 0.02 * max(per):
                F.append('bars: two scales')
    for c_, s in sq.items():
        if len(s) > 1:
            F.append(f'mark size: {sorted(s)}')
    if m['page'] != list(size):
        F.append(f'page scrolls to {m["page"]}')
    return F


def draw(card, html, out, chrome, S, K, render=True, plant=''):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build: Playwright for Python is not installed')
        sys.exit(3)
    if not Path(chrome).exists():
        print(f'build: no browser at {chrome}')
        sys.exit(3)
    H = HEIGHT.get(card, W)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        p = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        p.goto(Path(html).resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => true)')
        p.evaluate('Promise.all([...document.images].map(i => i.decode()))')
        if plant:
            p.evaluate('() => { ' + PLANT_JS[plant] + ' }')
            p.evaluate('Promise.all([...document.images].map(i => i.decode()))')
        m = p.evaluate(MEASURE_JS)
        F = faults_of(card, m, S, K)
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / W:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in m['texts'] if t['lines']]
        (out / f'layout_{card}.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if render:
            p.screenshot(path=str(out / (f'figure_{card}.png' if not F else f'faulty_{card}.png')), full_page=False)
        b.close()
    return F, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--card', type=int, required=True, choices=range(1, 5))
    ap.add_argument('--outdir', required=True)
    g = ap.add_mutually_exclusive_group()
    for o in ('--render', '--measure', '--html-only'):
        g.add_argument(o, action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=[''] + sorted(PLANT_JS))
    a = ap.parse_args()
    S, K = load(a.card)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for n in (f'figure_{a.card}.html', f'figure_{a.card}.png', f'layout_{a.card}.tsv'):
        if (out / n).exists():
            sys.exit(f'build: {n} exists')
    (out / f'figure_{a.card}.html').write_text(page(a.card, S, K), encoding='utf-8')
    if a.html_only:
        print(f'build: wrote figure_{a.card}.html ({len(S)} texts, {len(K)} marks); no browser opened')
        return 0
    F, m = draw(a.card, out / f'figure_{a.card}.html', out, a.chrome, S, K, render=a.render, plant=a.plant)
    for f in F:
        print('FAULT', f)
    small = min(t['fs'] for t in m['texts'])
    print(f'build: card {a.card} {"FAIL" if F else "PASS"} ({len(m["texts"])} texts read back, {len(m["marks"])} marks; at 390 pixels wide the smallest text is {small * 390 / W:.2f} px'
          + ('; figure written)' if a.render and not F else ')'))
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())
