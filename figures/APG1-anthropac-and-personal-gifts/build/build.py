"""Draws one of the seven cards from elements.tsv: figure_<n>.html (the fonts written into it), then opens it in Chrome through Playwright for Python and
tests the layout; with --render it also writes figure_<n>.png (the page at scale 2: 3000 by 3000 pixels, card 3 3000 by 3750) and layout_<n>.tsv.
Every text and every mark of the card is a row of elements.tsv; the page draws each once and the test reads each back.
Tests, at the size of a picture shown 390 pixels wide: every text at least 9 px; no text outside the margin; no two texts overlapping; no text wider
than its box; at least 60 pixels of the picture (30 on the page) between any letter and any rule; the title at most 3 lines, the line of what is
counted at most 3, the foot at most 3; no break inside a date, a count or a share; every text read back equal to its row of elements.tsv, and no text
drawn that has no row; every mark read back: one for each row, none more, in its group, in its color, squares of one size, each dot at its date or
share on its axis, each bar at its share of its track; the tracks of one card one width (bar tracks one left edge too), to one pixel of the picture.
--plant <name> plants a fault, which its own test must then refuse: small, margin, overlap, title_long, rule, text, extra_text, mark_more, mark_less,
wrong_block, mark_color, mark_size, dot, bar, track_short (one track shortened: refused by the test that the tracks of one card share one scale).
Usage: python3 -I -B build/build.py --card <1-7> --outdir <folder> [--render | --measure | --html-only] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import datetime as dt
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
W = 1500
HEIGHT = {3: 1875}
MARGIN = 44
TRACK4 = 960         # card 4: both tracks this wide on the page (1920 in the picture); the numbers sit in one column to the right
CLEAR = 30          # page pixels between a letter and a rule: 60 in the picture
PAPER, INK, MUTED, GREY = '#f6f3ec', '#1c1d1b', '#4f524a', '#cdc7ba'
RED, TINT = '#c8102e', '#f6dede'
COL = {'red': RED, 'ink': INK, 'grey': GREY}
AXIS3 = ('2025-01-01', '2026-12-01')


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


NOBREAK = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? (?:[0-9]{4}|[0-9]{1,2}(?![0-9])(?:, [0-9]{4})?)|[0-9]+ of (?:the (?:other )?)?[0-9]+|\+?[0-9]+(?:%| points)|[0-9]+ members')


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
    S = {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}
    K = [e for e in rows if e['kind'] != 'text']
    return S, K


def frac_date(d):
    a, b = (dt.date.fromisoformat(x).toordinal() for x in AXIS3)
    return (dt.date.fromisoformat(d).toordinal() - a) / (b - a) * 100


def at(value):
    """a mark's value: its color and its place on its track, in percent"""
    c, x = value.split(' ')
    return c, (frac_date(x) if '-' in x else float(x))


def page(card, S, K):
    t = lambda k, cls='': f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k, cls='': f'<span class="{cls}" data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    c = f'c{card}.'
    marks = {m['element_id']: m for m in K}

    def squares(group, cls='sq'):
        ms = [m for m in K if m['element_id'].startswith(f'{c}{group}.')]
        return f'<div class="grid {cls}" data-group="{group}">' + ''.join(f'<i data-mk="{m["element_id"]}" class="{m["value"]}"></i>' for m in ms) + '</div>'
    if card in (1, 7):
        body = (f'<div class="draw">'
                f'<div class="blk">{t(c + "a.label", "bl")}<div class="row">{squares("A")}<div class="share pink">{t(c + "a.pct", "big red")}</div></div></div>'
                f'<div class="blk">{t(c + "b.label", "bl")}<div class="row">{squares("B")}<div class="share">{t(c + "b.pct", "big")}</div></div></div></div>')
    elif card == 2:
        n = len([k for k in S if k.endswith('.name')])
        rows = []
        for i in range(1, n + 1):
            r = f'{c}r{i:02d}'
            _, a = at(marks[r + '.m446']['value'])
            _, b = at(marks[r + '.m87']['value'])
            lo, hi = min(a, b), max(a, b)
            first = ' first' if i == 1 else ''
            rows.append(f'<div class="er{first}">{t(r + ".name", "en")}<div class="et" data-track="x"><i class="join {"red" if i == 1 else "grey"}" style="left:{lo:.4f}%;width:{hi - lo:.4f}%"></i>'
                        f'<i data-mk="{r}.m446" class="dot{" o" if marks[r + ".m446"]["value"].startswith("red") else ""} {marks[r + ".m446"]["value"].split(" ")[0]}" style="left:{a:.4f}%"></i>'
                        f'<i data-mk="{r}.m87" class="dot {marks[r + ".m87"]["value"].split(" ")[0]}" style="left:{b:.4f}%"></i></div>{t(r + ".gap", "eg" + (" red" if i == 1 else ""))}</div>')
        axis = ''.join(f'<span class="ax" data-el="{c}axis.{x}" style="left:{x}%">{escape(S[c + "axis." + str(x)])}</span>' for x in (0, 25, 50, 75, 100))
        body = (f'<div class="draw"><div class="key2"><span class="kd"><i class="dot k red"></i><i class="dot k ink"></i></span>{sp(c + "key.87")}'
                f'<span class="kd"><i class="dot k o red"></i><i class="dot k grey"></i></span>{sp(c + "key.446")}<span class="kgap">{sp(c + "key.gap")}</span></div>'
                f'{"".join(rows)}<div class="er" data-box="1"><div class="en"></div><div class="et axisrow">{axis}</div><div class="eg"></div></div></div>')
    elif card == 3:
        n = len([k for k in S if k.endswith('.name')])
        first = [i for i in range(1, n + 1) if at(marks[f'{c}r{i:02d}.dot']['value'])[1] < at(marks[f'{c}r{i:02d}.sq']['value'])[1]]
        late = [i for i in range(1, n + 1) if i not in first]
        half = (n + 2) // 2

        def row(i):
            r = f'{c}r{i:02d}'
            _, a = at(marks[r + '.dot']['value'])
            _, b = at(marks[r + '.sq']['value'])
            lo, hi = min(a, b), max(a, b)
            return (f'<div class="fr">{t(r + ".name", "fn" + (" ink" if i in late else ""))}<div class="ft" data-track="x"><i class="fl" style="left:{lo:.4f}%;width:{hi - lo:.4f}%"></i>'
                    f'<i data-mk="{r}.dot" class="dot red" style="left:{a:.4f}%"></i><i data-mk="{r}.sq" class="fsq ink" style="left:{b:.4f}%"></i></div></div>')
        d1 = frac_date('2026-06-29')
        ax = (f'<div class="fr axr"><div class="fn"></div><div class="ft"><span class="ax3" data-el="{c}axis.2025-01" style="left:0%">{escape(S[c + "axis.2025-01"])}</span>'
              f'<span class="ax3 mid3" data-el="{c}axis.2026-01" style="left:{frac_date("2026-01-01"):.4f}%">{escape(S[c + "axis.2026-01"])}</span></div></div>')
        col1 = ''.join(row(i) for i in first[:half])
        col2 = ''.join(row(i) for i in first[half:]) + f'<div class="fr gap7">{t(c + "pacfirst", "fn ink b")}</div>' + ''.join(row(i) for i in late)
        ax2 = (f'<div class="fr axr" data-box="1"><div class="fn"></div><div class="ft"><span class="ax3 red b" data-el="{c}d1" style="right:calc({100 - d1:.4f}% + {CLEAR + 4}px)">'
               f'{txt(S[c + "d1"])}</span></div></div>')
        head = (f'<div>{t(c + "kicker", "kicker")}<div class="hd3">{t(c + "title", "title t3")}<div class="bigbox"><div class="big red">{sp(c + "big")}</div>'
                f'{t(c + "big.label", "bigl")}</div></div></div>')
        body = (f'<div class="draw3">'
                f'<div class="cols"><div class="col">{ax}<div class="rows">{col1}<div class="d1w"><i class="d1" data-rule="d1a" style="left:{d1:.4f}%"></i></div></div></div>'
                f'<div class="col">{ax2}<div class="rows">{col2}<div class="d1w"><i class="d1" data-rule="d1b" style="left:{d1:.4f}%"></i></div></div></div></div></div>')
    elif card == 4:
        def bar(k):
            col, w = at(marks[c + k]['value'])
            return f'<div class="track" data-track="x"><i data-mk="{c}{k}" class="bar {col}" style="width:{w:.4f}%"></i></div>'
        body = (f'<div class="draw">'
                f'<div class="b4">{t(c + "bar1.label", "bl")}<div class="brow">{bar("bar1")}{t(c + "bar1.pct", "mid red")}</div></div>'
                f'<div class="b4">{t(c + "bar2.label", "bl")}<div class="brow">{bar("bar2")}{t(c + "bar2.pct", "big red")}</div></div></div>')
    elif card == 5:
        cols = []
        for q in range(4):
            col, h = at(marks[f'{c}col{q}.bar']['value'])
            cols.append(f'<div class="c5">{t(c + f"col{q}.pct", ("big5 red" if q == 3 else "big5"))}<div class="track5" data-track="y"><i data-mk="{c}col{q}.bar" class="bar5 {col}" style="height:{h:.4f}%"></i></div>'
                        f'{t(c + f"col{q}.name", "cn")}{t(c + f"col{q}.n", "cnn")}</div>')
        body = f'<div class="draw"><div class="cols5">{"".join(cols)}</div>{t(c + "markers", "mk5")}</div>'
    elif card == 6:
        col, w = at(marks[c + 'bar']['value'])
        body = (f'<div class="draw">{t(c + "bar.label", "bl")}<div class="brow6"><div class="track tall" data-track="x"><i data-mk="{c}bar" class="bar {col}" style="width:{w:.4f}%"></i>'
                f'<span class="in6" data-el="{c}bar.pct">{escape(S[c + "bar.pct"])}</span></div><div class="rest6">{t(c + "bar.rest", "mid")}</div></div>'
                f'{t(c + "people.label", "bl")}<div class="pp">{squares("F", "sq6")}{squares("O", "sq6")}</div>'
                f'<div class="pk">{sp(c + "people.f", "red b")}<span class="sp6"></span>{sp(c + "people.o", "b")}</div></div>')
    if card != 3:
        head = f'<div>{t(c + "kicker", "kicker")}{t(c + "title", "title" + (" long" if len(S[c + "title"]) > 75 else ""))}</div>'
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts()}\n{CSS.replace("@H@", str(HEIGHT.get(card, W)))}\n</style></head><body><div class="wrap">\n'
            f'{head}\n{body}\n<div>{t(c + "counted", "counted" + (" c3thin" if card == 3 else ""))}<div class="foot" data-box="1">{sp(c + "foot")}</div></div>\n</div></body></html>')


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
.blk{{margin-top:6px}} .blk+.blk{{margin-top:34px}}
.bl{{font-size:44px;font-weight:800;letter-spacing:-1px;line-height:1.12;margin-bottom:10px}}
.row{{display:flex;gap:28px;align-items:stretch}}
.grid.sq{{display:grid;grid-template-columns:repeat(30,28px);gap:4px;width:{30 * 32 - 4}px;align-content:start}}
.grid i{{display:block;width:28px;height:28px}}
.share{{flex:1 1 auto;display:flex;align-items:center;justify-content:center;min-height:140px}}
.pink{{background:{TINT}}}
.big{{font-size:170px;font-weight:800;letter-spacing:-8px;line-height:1}}
.mid{{font-size:110px;font-weight:800;letter-spacing:-4px;line-height:1}}
.key2{{display:flex;align-items:center;gap:14px;font-size:36px;color:{MUTED};letter-spacing:-.5px;margin-bottom:14px;white-space:nowrap}}
.kd{{display:inline-flex;gap:6px}} .kgap{{margin-left:auto}}
.dot{{position:absolute;top:50%;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;display:block}}
.dot.o{{background:{PAPER}!important;border:6px solid}} .dot.o.red{{border-color:{RED}}} 
.dot.k{{position:static;margin:0;display:inline-block}}
.er{{display:flex;align-items:center;height:40px}} .er.first{{height:96px}}
.en{{width:290px;font-size:36px;font-weight:700;letter-spacing:-.6px;white-space:nowrap}}
.er.first .en{{font-size:44px;font-weight:800;color:{RED}}}
.et{{position:relative;flex:1 1 auto;height:100%}}
.join{{position:absolute;top:50%;height:8px;margin-top:-4px;display:block}}
.eg{{width:330px;text-align:right;font-size:36px;font-weight:700;letter-spacing:-.6px;white-space:nowrap}}
.er.first .eg{{font-size:54px;font-weight:800;letter-spacing:-1.5px}}
.axisrow{{height:44px}} .ax{{position:absolute;top:4px;transform:translateX(-50%);font-size:35px;color:{MUTED};white-space:nowrap}}
.draw3{{display:flex;flex-direction:column;gap:8px}}
.hd3{{display:flex;gap:30px;align-items:flex-start;margin-top:8px}} .t3{{font-size:56px;letter-spacing:-1.4px;flex:1 1 auto;margin-top:0}} .bigbox{{flex:0 0 400px;text-align:right}} .bigbox .big{{font-size:104px;letter-spacing:-4px;white-space:nowrap}} .bigbox .bigl{{margin-top:6px}}
.bigl{{font-size:42px;font-weight:800;letter-spacing:-1px;line-height:1.1}}
.cols{{display:flex;gap:56px;margin-bottom:34px}} .c3thin{{font-weight:400}} .col{{flex:1 1 0;--nw:360px}}
.rows{{position:relative}}
.fr{{display:flex;align-items:center;height:34.8px}}
.fn{{width:360px;flex:0 0 360px;font-size:34.7px;letter-spacing:-.7px;white-space:nowrap;line-height:1}}
.fn.ink{{font-weight:700}}
.ft{{position:relative;flex:1 1 auto;height:100%}}
.fl{{position:absolute;top:50%;height:4px;margin-top:-2px;background:#8f8a7f;display:block}}
.ft .dot{{width:20px;height:20px;margin:-10px 0 0 -10px}}
.fsq{{position:absolute;top:50%;width:18px;height:18px;margin:-9px 0 0 -9px;display:block}}
.axr{{height:42px;margin-bottom:4px}} .mid3{{transform:translateX(-50%)}} .ax3.red{{color:{RED}}} .ax3{{position:absolute;top:0;font-size:35px;color:{MUTED};white-space:nowrap}}
.gap7{{margin-top:8px}}
.d1w{{position:absolute;left:360px;right:0;top:0;bottom:0;pointer-events:none}} .d1{{position:absolute;top:0;bottom:0;width:4px;margin-left:-2px;background:{RED};display:block;opacity:.85}}
.b4+.b4{{margin-top:110px}}
.brow{{display:flex;align-items:center;gap:30px}}
.b4 .brow{{display:grid;grid-template-columns:{TRACK4}px 1fr;column-gap:30px}}
.track{{position:relative;flex:1 1 auto;height:190px;background:{GREY}}}
.b4 .track{{width:{TRACK4}px}}
.bar{{position:absolute;left:0;top:0;bottom:0;display:block}}
.cols5{{display:flex;gap:40px;height:640px}}
.c5{{flex:1 1 0;display:flex;flex-direction:column;align-items:stretch;text-align:center}}
.big5{{font-size:120px;font-weight:800;letter-spacing:-5px;line-height:1;margin-bottom:12px}}
.track5{{position:relative;flex:1 1 auto;background:#e4dfd4}}
.bar5{{position:absolute;left:0;right:0;bottom:0;display:block}}
.cn{{font-size:44px;font-weight:800;letter-spacing:-1px;margin-top:12px}} .cnn{{font-size:38px;color:{MUTED};letter-spacing:-.5px}}
.mk5{{font-size:38px;line-height:1.18;letter-spacing:-.5px;margin-top:22px}}
.brow6{{display:flex;align-items:center;gap:30px;margin-bottom:44px}}
.track.tall{{height:170px;background:{INK}}}
.in6{{position:absolute;left:36px;top:50%;transform:translateY(-50%);font-size:130px;font-weight:800;color:#fff;letter-spacing:-5px;line-height:1}}
.rest6{{width:240px}} .rest6 .mid{{font-size:96px}}
.pp{{display:flex;flex-wrap:wrap;gap:6px;width:100%}}
.grid.sq6{{display:contents}}
.grid.sq6 i{{width:62px;height:62px}}
.pk{{font-size:44px;letter-spacing:-.8px;margin-top:16px}} .sp6{{display:inline-block;width:40px}}"""

PLANT_JS = {
    'small': "document.querySelector('.counted').style.fontSize = '24px'",
    'margin': "document.querySelector('.kicker').style.marginLeft = '-60px'",
    'overlap': "document.querySelector('.foot').style.marginTop = '-60px'",
    'title_long': "document.querySelector('.title').style.fontSize = '130px'",
    'rule': "const r = document.createElement('i'); r.dataset.rule = 'planted'; r.style.cssText = 'position:absolute;display:block;height:3px;background:#000;left:60px;right:60px;top:' + (document.querySelector('.title').getBoundingClientRect().bottom + 6) + 'px'; document.body.append(r)",
    'text': "const e = [...document.querySelectorAll('[data-el]')].find(e => /[0-9]/.test(e.textContent)); e.firstChild.textContent = e.textContent.replace(/[0-9]/, d => String((+d + 1) % 10)); e.replaceChildren(e.textContent)",
    'extra_text': "const e = document.querySelector('.counted').cloneNode(true); e.dataset.el = e.dataset.el + '.x'; document.querySelector('.counted').after(e)",
    'mark_more': "const m = document.querySelector('[data-mk]'); m.after(m.cloneNode(true))",
    'mark_less': "const m = [...document.querySelectorAll('[data-mk]')].pop(); m.remove()",
    'wrong_block': "const gs = document.querySelectorAll('[data-group]'); gs[0].append(gs[1].querySelector('[data-mk]'))",
    'mark_color': "const m = [...document.querySelectorAll('[data-mk]')].pop(); m.className = m.className.includes('red') ? m.className.replace('red', 'ink') : m.className.replace(/grey|ink/, 'red')",
    'mark_size': "const ms = document.querySelectorAll('[data-group] [data-mk]'); ms[ms.length >> 1].style.width = '40px'",
    'dot': "const d = document.querySelector('[data-mk].dot'); d.style.left = (parseFloat(d.style.left) + 3) + '%'",
    'track_short': "const t = document.querySelectorAll('[data-track]'), e = t[t.length - 1], r = e.getBoundingClientRect(), y = e.dataset.track === 'y'; e.style.flex = '0 0 ' + ((y ? r.height : r.width) * 0.87) + 'px'; e.style[y ? 'height' : 'width'] = ((y ? r.height : r.width) * 0.87) + 'px'",
    'bar': "const b = document.querySelector('[data-mk].bar, [data-mk].bar5'); if (b.style.width) b.style.width = (parseFloat(b.style.width) + 3) + '%'; else b.style.height = (parseFloat(b.style.height) + 3) + '%'",
}
PLANTS = {'small': 'all', 'margin': 'all', 'overlap': 'all', 'title_long': 'all', 'rule': 'all', 'text': 'all', 'extra_text': 'all', 'mark_more': 'all', 'mark_less': 'all',
          'wrong_block': (1, 6, 7), 'mark_color': 'all', 'mark_size': (1, 6, 7), 'dot': (2, 3), 'bar': (4, 5, 6), 'track_short': (2, 4, 5)}

MEASURE_JS = r"""() => {
  const out = {texts: [], nb: [], marks: [], rules: [], page: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]};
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
  for (const el of document.querySelectorAll('[data-dup]')) { const q = el.getBoundingClientRect(); out.texts.push({el: el.dataset.dup + '#2', fs: parseFloat(getComputedStyle(el).fontSize),
    lines: [{x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}], text: el.textContent, box: [q.left - 2, q.right + 2], dup: true}); }
  for (const s of document.querySelectorAll('.nb')) out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el,
    parts: [...s.getClientRects()].filter(q => q.width > 0.5).length});
  for (const m of document.querySelectorAll('[data-mk]')) { const q = m.getBoundingClientRect(), g = m.closest('[data-group]'), tr = m.closest('[data-track]');
    const t = tr ? tr.getBoundingClientRect() : null, cs = getComputedStyle(m);
    const color = (m.classList.contains('o') ? cs.borderTopColor : cs.backgroundColor);
    out.marks.push({id: m.dataset.mk, group: g ? g.dataset.group : null, color: color, w: q.width, h: q.height, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom,
      track: t ? [t.left, t.top, t.width, t.height, tr.dataset.track] : null, cls: m.className}); }
  for (const r of document.querySelectorAll('[data-rule]')) { const q = r.getBoundingClientRect(); out.rules.push({id: r.dataset.rule, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom}); }
  return out;
}"""

FLOOR = 9
LINES = {'title': 3, 'counted': 3, 'foot': 3}


def rgb(h):
    return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def dist(a, b):
    dx = max(0, max(a['x0'], b['x0']) - min(a['x1'], b['x1']))
    dy = max(0, max(a['y0'], b['y0']) - min(a['y1'], b['y1']))
    return (dx * dx + dy * dy) ** .5


def faults_of(card, m, S, K):
    size = (W, HEIGHT.get(card, W))
    F, k390 = [], 390 / size[0]
    for t in m['texts']:
        if t['fs'] * k390 + 1e-6 < FLOOR:
            F.append(f'size {t["el"]}: {t["fs"] * k390:.2f} px at 390, under {FLOOR}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > size[0] - MARGIN + 0.5 or L['y0'] < 14 or L['y1'] > size[1] - 14:
                F.append(f'outside {t["el"]}')
            if L['x1'] > t['box'][1] + 1.5 or L['x0'] < t['box'][0] - 1.5:
                F.append(f'cut {t["el"]}: wider than its box')
    # letters, not line boxes: Inter's line box runs 0.97 em above the baseline and 0.24 below; its letters (capitals and ascenders) about 0.76 above and 0.21 below
    al = [(t['el'], dict(L, y0=L['y0'] + 0.2 * t['fs'], y1=L['y1'] - 0.03 * t['fs'])) for t in m['texts'] for L in t['lines']]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > 4:
                F.append(f'overlap {a} / {b}')
    for r in m['rules']:
        for a, L in al:
            if dist(r, L) < CLEAR - 0.5:
                F.append(f'rule {r["id"]}: {dist(r, L):.1f} px from {a} on the page, under {CLEAR}')
    for t in m['texts']:
        part = t['el'].split('.', 1)[1]
        if part in LINES and len(t['lines']) > LINES[part]:
            F.append(f'lines {part}: {len(t["lines"])}')
    F += [f'break inside "{s["text"]}" ({s["el"]})' for s in m['nb'] if s['parts'] != 1]
    got = {t['el']: t['text'] for t in m['texts'] if not t.get('dup')}
    F += [f'read-back {k}: not its row of elements.tsv' for k in sorted(set(S) | set(got)) if S.get(k) != got.get(k)]
    for t in m['texts']:
        if t.get('dup') and S.get(t['el'][:-2]) != t['text']:
            F.append(f'read-back {t["el"]}: not its row of elements.tsv')
    # marks
    want = {k['element_id']: k for k in K}
    have = {}
    for q in m['marks']:
        have.setdefault(q['id'], []).append(q)
    for k in sorted(set(want) | set(have)):
        n = len(have.get(k, []))
        if n != 1 or k not in want:
            F.append(f'marks {k}: drawn {n} times for {1 if k in want else 0} rows')
    sq = []
    for k, qs in have.items():
        if k not in want or len(qs) != 1:
            continue
        q, e = qs[0], want[k]
        col, val = at(e['value']) if ' ' in e['value'] else (e['value'], None)
        if q['color'] != rgb(COL[col]):
            F.append(f'mark color {k}: {q["color"]} for {col}')
        if e['kind'] == 'square':
            sq.append((round(q['w'], 1), round(q['h'], 1)))
            if q['group'] != k.split('.')[1]:
                F.append(f'group {k}: drawn in {q["group"]}')
        elif e['kind'] == 'dot':
            x0, y0, w0, h0, ax = q['track']
            if abs((q['x0'] + q['x1']) / 2 - (x0 + val / 100 * w0)) > 0.6:
                F.append(f'dot {k}: not at {e["value"]}')
        elif e['kind'] == 'bar':
            x0, y0, w0, h0, ax = q['track']
            got_ = (q['x1'] - q['x0']) / w0 * 100 if ax == 'x' else (q['y1'] - q['y0']) / h0 * 100
            if abs(got_ - val) > 0.15 or (ax == 'x' and abs(q['x0'] - x0) > 0.6) or (ax == 'y' and abs(q['y1'] - (y0 + h0)) > 0.6):
                F.append(f'bar {k}: {got_:.2f}% of its track for {val:.2f}%')
    # one scale: the tracks of one axis on a card are one width (bar tracks also one left edge), to half a page pixel (one pixel of the picture)
    tr = {}
    for q in m['marks']:
        if q['track'] and q['id'] in want:
            tr.setdefault(q['track'][4], []).append((q['id'], want[q['id']]['kind'], q['track']))
    for ax, L in tr.items():
        i = 2 if ax == 'x' else 3
        if max(T[i] for _, _, T in L) - min(T[i] for _, _, T in L) > 0.5:
            F.append(f'track {ax}: {"widths" if ax == "x" else "heights"} {sorted(set(round(T[i], 1) for _, _, T in L))} on one card')
        b = [T[i - 2] for _, kd, T in L if kd == 'bar']
        if b and max(b) - min(b) > 0.5:
            F.append(f'track {ax}: bar tracks start at {sorted(set(round(x, 1) for x in b))}')
    if len(set(sq)) > 1:
        F.append(f'mark size: {sorted(set(sq))}')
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
        if plant:
            p.evaluate('() => { ' + PLANT_JS[plant] + ' }')
        m = p.evaluate(MEASURE_JS)
        F = faults_of(card, m, S, K)
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / W:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in m['texts'] if t['lines']]
        (out / f'layout_{card}.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if render and not F:
            p.screenshot(path=str(out / f'figure_{card}.png'), full_page=False)
        if render and F:
            p.screenshot(path=str(out / f'faulty_{card}.png'), full_page=False)
        b.close()
    return F, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--card', type=int, required=True, choices=range(1, 8))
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
    near = min([dist(r, L) for r in m['rules'] for t in m['texts'] for L in t['lines']] or [0])
    print(f'build: card {a.card} {"FAIL" if F else "PASS"} ({len(m["texts"])} texts read back, {len(m["marks"])} marks; at 390 pixels wide the smallest text is {small * 390 / W:.2f} px'
          + (f'; nearest letter to a rule {2 * near:.0f} px of the picture' if m['rules'] else '') + ('; figure written)' if a.render and not F else ')'))
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())
