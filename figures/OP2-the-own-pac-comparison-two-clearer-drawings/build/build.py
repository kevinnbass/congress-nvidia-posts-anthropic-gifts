"""Draws the two cards from elements.tsv: figure_a.html and figure_b.html (the fonts written into each), then opens each in Chrome through
Playwright for Python and tests its layout; with --render it also writes figure_a.png and figure_b.png (the page at scale 2: 3000 pixels wide).
Every text and every mark of a card is a row of elements.tsv; the page draws each once and the test reads each back.
Tests, at the size of a picture shown 390 pixels wide: every text at least 9 px; no text outside the margin; no two texts overlapping; no text over
a mark; the title at most 3 lines, the line of what is counted at most 2, the foot at most 5; the line of what is counted directly after the title;
no break inside a date, a count or a share; every text read back equal to its row of elements.tsv, and no text drawn that has no row; every mark
read back: one for each row, none more, in its color, marks of a kind of one size; each dot at its share on its track, each bar from the track's
left edge to its share, each strip mark at its gap on the strip's scale, the strip marks in the order of the ranked rows; all tracks of a kind one
width and one left edge (one scale), to one pixel of the picture; on card A each printed share (85%, 30%) centred within 5 scale points of its
own dot and nearer it than the other dot; on card B every two of the 16 strip marks, and each mark and the zero line, at least 2 pixels apart
on the 3000-pixel picture (marks alternate above and below the line in rank order).
--plant <name> plants a fault, which its own test must then refuse (see PLANT_JS; each names its card).
Usage: python3 -I -B build/build.py --outdir <folder> [--render | --measure | --html-only] [--figure a|b|both] [--chrome <path>] [--plant <name>]
Refuses a file that exists; removes nothing. Exit codes: 0 done; 1 a test failed; 3 no browser."""
import argparse
import re
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
W = 1500
HEIGHT = {'a': 1900, 'b': 1580}
MARGIN = 44
STRIP = (-5.0, 60.0)     # the strip's scale in points; every gap of the 16 lies inside it
PAPER, INK, MUTED, GREY, SOFT, PINK, ROSE = '#f6f3ec', '#1c1d1b', '#4f524a', '#cdc7ba', '#8f8a7f', '#f6dede', '#e58a97'
RED = '#c8102e'
COL = {'red': RED, 'ink': INK, 'grey': GREY, 'muted': SOFT, 'rose': ROSE}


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


NOBREAK = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? (?:[0-9]{4}|[0-9]{1,2}(?![0-9])(?:, [0-9]{4})?)|\$[0-9,]+ or more|[0-9]+ percentage points|[0-9]+ members|[0-9]+ of [0-9]+|[0-9]+ companies|[0-9]+ others')


def txt(s):
    out, i = [], 0
    for m in NOBREAK.finditer(s):
        out.append(escape(s[i:m.start()]))
        out.append(f'<span class="nb">{escape(m.group(0))}</span>')
        i = m.end()
    out.append(escape(s[i:]))
    return ''.join(out)


def load(fig):
    rows = [e for e in tsv(E / 'elements.tsv') if e['figure'] == fig]
    return {e['element_id']: e['text'] for e in rows if e['kind'] == 'text'}, [e for e in rows if e['kind'] != 'text']


def at(value):
    c, x = value.split(' ')
    return c, float(x)


def head(S, t):
    mid = ''.join(t(k, k) for k in ('deck', 'title2') if k in S)
    return f'<div class="head">{t("kicker", "kicker")}{t("title", "title")}{mid}{t("counted", "counted")}</div>'


def page_a(S, K):
    t = lambda k, cls='': f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k, cls='': f'<span class="{cls}" data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    marks = {m['element_id']: m for m in K}

    def dots(r, join, extra=''):
        a, b = at(marks[r + '.moth']['value']), at(marks[r + '.mown']['value'])
        lo, hi = min(a[1], b[1]), max(a[1], b[1])
        return (f'<div class="et" data-track="dot"><i class="join {join}" style="left:{lo:.4f}%;width:{hi - lo:.4f}%"></i>'
                f'<i data-mk="{r}.moth" class="dot{" o" if a[0] == "red" else ""} {a[0]}" style="left:{a[1]:.4f}%"></i>'
                f'<i data-mk="{r}.mown" class="dot {b[0]}" style="left:{b[1]:.4f}%"></i>{extra}</div>')
    n = len([k for k in S if re.fullmatch(r'r\d\d\.name', k)])
    rows = []
    for i in range(1, n + 1):
        r = f'r{i:02d}'
        if i == 1:
            v_own, v_oth = at(marks[r + '.mown']['value'])[1], at(marks[r + '.moth']['value'])[1]
            # each printed share is centred on its own dot; its label stands beside it (85%: to its left; 30%: to its right)
            extra = (f'<div class="lab up n" style="left:{v_own:.4f}%">{sp(r + ".own.num", "num red")}</div>'
                     f'<div class="lab up l" style="right:{100 - v_own:.4f}%">{sp(r + ".own.lab", "lt")}</div>'
                     f'<div class="lab dn n" style="left:{v_oth:.4f}%">{sp(r + ".oth.num", "num red")}</div>'
                     f'<div class="lab dn l" style="left:{v_oth:.4f}%">{sp(r + ".oth.lab", "lt")}</div>')
            rows.append(f'<div class="r1" data-row="{r}" data-box="1"><div class="r1line">{t(r + ".name", "en")}{dots(r, "red", extra)}'
                        f'<div class="eg">{sp(r + ".gap", "red g1")}</div></div></div>')
        else:
            rows.append(f'<div class="er" data-row="{r}">{t(r + ".name", "en")}{dots(r, "grey")}{t(r + ".gap", "eg")}</div>')
    axis = ''.join(f'<span class="ax" data-el="axis.{x}" style="left:{x}%">{escape(S["axis." + str(x)])}</span>' for x in (0, 25, 50, 75, 100))
    rows.append(f'<div class="er axr" data-box="1"><div class="en"></div><div class="et">{axis}</div><div class="eg"></div></div>')
    un = []
    for j in range(1, 10):
        u = f'u{j:02d}'
        if u + '.name' not in S:
            break
        if u + '.mown' in marks:
            un.append(f'<div class="er nr" data-row="{u}" data-box="1">{t(u + ".name", "en")}{dots(u, "grey")}<div class="eg"></div>{t(u + ".note", "note")}</div>')
        else:
            un.append(f'<div class="er nr" data-row="{u}" data-box="1">{t(u + ".name", "en")}<div class="et"></div><div class="eg"></div>{t(u + ".note", "note")}</div>')
    key = (f'<div class="key"><span class="kd"><i class="dot k red"></i><i class="dot k ink"></i></span>{sp("key.own")}'
           f'<span class="kd"><i class="dot k o red"></i><i class="dot k grey"></i></span>{sp("key.other")}<span class="kgap">{sp("key.gap")}</span></div>')
    body = (f'<div class="draw">{t("read", "read")}{key}{"".join(rows)}<div class="nrbox">{t("nr.label", "nrl")}{"".join(un)}{t("nopac", "nrl np")}</div></div>')
    return wrap('a', f'{head(S, t)}\n{body}\n<div><div class="foot" data-box="1">{sp("foot")}</div></div>')


def page_b(S, K):
    t = lambda k, cls='': f'<div class="t {cls}" data-el="{k}">{txt(S[k])}</div>'  # noqa: E731
    sp = lambda k, cls='': f'<span class="{cls}" data-el="{k}">{txt(S[k])}</span>'  # noqa: E731
    marks = {m['element_id']: m for m in K}

    def bar(k, lab):
        c, v = at(marks[k]['value'])
        return (f'<div class="bl">{sp(k + ".num", "bnum " + ("red" if lab == "r" else "inkt"))} {sp(k + ".lab", "blab")}</div>'
                f'<div class="bt" data-track="bar"><i data-mk="{k}" class="bar {c}" style="width:{v:.4f}%"></i></div>')

    def block(b, cls):
        note = t(b + '.note', 'bnote') if b + '.note' in S else ''
        lab = 'r' if cls == 'one' else 'k'
        return (f'<div class="blk {cls}" data-box="1"><div class="bh">{t(b + ".name", "bname")}{t(b + ".gap", "bgap")}</div>{note}'
                f'{bar(b + ".own", lab)}{bar(b + ".oth", lab)}</div>')
    ends = {0: ';transform:none', 100: ';transform:translateX(-100%)'}
    axis = ''.join(f'<span class="ax" data-el="axis.{x}" style="left:{x}%{ends.get(x, "")}">{escape(S["axis." + str(x)])}</span>' for x in (0, 25, 50, 75, 100))
    lo, hi = STRIP
    ticks = []
    pos = {}
    for j, m in enumerate(x for x in K if x['kind'] == 'tick'):
        c, v = at(m['value'])
        p = (v - lo) / (hi - lo) * 100
        pos[m['element_id']] = p
        # in rank order the marks stand alternately below and above the line, so two close gaps (AT&T, Boeing) stay two marks;
        # the first stands below, so that each of the four labelled marks (places 1, 2, the middle, the last) is on its label's side
        ticks.append(f'<i data-mk="{m["element_id"]}" class="tick {c} {"lo" if j % 2 == 0 else "hi"}" style="left:{p:.4f}%"></i>')
    n = len(pos)
    mid = next(m['element_id'] for m in K if m['kind'] == 'tick' and m['value'].startswith('ink '))
    zero = (0 - lo) / (hi - lo) * 100
    labs = (f'<span class="sl dn" data-el="s.lab.first" style="right:{100 - pos["s01"]:.4f}%;transform:translateX(12px)">{txt(S["s.lab.first"])}</span>'
            f'<span class="sl up" data-el="s.lab.next" style="left:{pos["s02"]:.4f}%;transform:translateX(-12px)">{txt(S["s.lab.next"])}</span>'
            f'<span class="sl dn" data-el="s.lab.mid" style="left:{pos[mid]:.4f}%;transform:translateX(-50%)">{txt(S["s.lab.mid"])}</span>'
            f'<span class="sl up" data-el="s.lab.low" style="left:{pos[f"s{n:02d}"]:.4f}%;transform:translateX(-12px)">{txt(S["s.lab.low"])}</span>'
            f'<span class="sl dn" data-el="s.zero" style="left:{zero:.4f}%;transform:translateX(-50%)">{txt(S["s.zero"])}</span>')
    strip = (f'<div class="strip" data-box="1">{t("s.title", "stitle")}<div class="st" data-track="strip"><i class="sline"></i>'
             f'<i class="zl" style="left:{zero:.4f}%"></i>{"".join(ticks)}{labs}</div></div>')
    body = (f'<div class="draw">{block("b1", "one")}{block("b2", "two")}<div class="axb" data-box="1"><div class="axt">{axis}</div></div>{strip}</div>')
    return wrap('b', f'{head(S, t)}\n{body}\n<div><div class="foot" data-box="1">{sp("foot")}</div></div>')


def wrap(fig, inner):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>\n{fonts()}\n{css(fig)}\n</style></head><body><div class="wrap">\n'
            f'{inner}\n</div></body></html>')


def css(fig):
    H = HEIGHT[fig]
    common = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:{W}px;height:{H}px;padding:30px 56px 26px;display:flex;flex-direction:column;justify-content:space-between}}
.kicker{{font-size:40px;font-weight:800;color:{RED};line-height:1.1;letter-spacing:-.5px}}
.title{{font-size:58px;font-weight:800;line-height:1.06;letter-spacing:-1.6px;margin-top:8px;text-wrap:balance}}
.deck{{font-size:44px;font-weight:800;color:{RED};line-height:1.1;letter-spacing:-1px;margin-top:8px}}
.title2{{font-size:50px;font-weight:800;line-height:1.06;letter-spacing:-1.3px;margin-top:10px;color:#4f524a}}
.counted{{margin-top:10px;font-size:36px;font-weight:700;line-height:1.14;letter-spacing:-.6px}}
.foot{{font-size:35px;color:#33352f;line-height:1.14;letter-spacing:-.6px;margin-top:8px}}
.nb{{white-space:nowrap}}
.red{{color:{RED}}}
i.red{{background:{RED}}} i.ink{{background:{INK}}} i.grey{{background:{GREY}}} i.muted{{background:{SOFT}}} i.rose{{background:{ROSE}}}
.ax{{position:absolute;top:2px;transform:translateX(-50%);font-size:35px;color:{MUTED};white-space:nowrap}}"""
    if fig == 'a':
        return common + f"""
.read{{font-size:35px;color:{INK};line-height:1.14;letter-spacing:-.6px;margin-bottom:12px;padding:8px 14px;border-left:6px solid {RED};background:#efebe2}}
.key{{display:flex;align-items:center;gap:12px;font-size:35px;color:{MUTED};letter-spacing:-.6px;margin-bottom:4px;white-space:nowrap}}
.kd{{display:inline-flex;gap:6px}} .kgap{{margin-left:auto}}
.dot{{position:absolute;top:50%;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;display:block}}
.dot.o{{background:{PAPER}!important;border:6px solid}} .dot.o.red{{border-color:{RED}}}
.dot.k{{position:static;margin:0;display:inline-block}}
.er{{display:flex;align-items:center;height:37px}}
.r1{{position:relative;height:214px;background:{PINK};margin:0 -14px 6px;padding:0 14px}}
.r1line{{position:absolute;left:14px;right:14px;top:72px;height:70px;display:flex;align-items:center}}
.en{{width:330px;flex:0 0 330px;font-size:35px;font-weight:700;letter-spacing:-.6px;white-space:nowrap}}
.r1 .en{{font-size:46px;font-weight:800;color:{RED}}}
.et{{position:relative;flex:1 1 auto;height:100%}}
.join{{position:absolute;top:50%;height:8px;margin-top:-4px;display:block}}
.eg{{width:300px;flex:0 0 300px;text-align:right;font-size:35px;font-weight:700;letter-spacing:-.6px;white-space:nowrap}}
.g1{{font-size:56px;font-weight:800;letter-spacing:-1.5px}}
.lab{{position:absolute;white-space:nowrap;line-height:1}}
.lab.n{{transform:translateX(-50%)}}
.lab.up.n{{bottom:56px}} .lab.up.l{{bottom:58px;transform:translateX(-64px)}}
.lab.dn.n{{top:56px}} .lab.dn.l{{top:69px;transform:translateX(64px)}}
.num{{font-size:50px;font-weight:800;letter-spacing:-1px}} .lt{{font-size:35px;font-weight:700;letter-spacing:-.6px;color:{INK}}}
.largest{{position:absolute;right:14px;top:146px;width:400px;text-align:right;font-size:35px;font-weight:700;line-height:1.08;letter-spacing:-.6px}}
.axr{{height:42px}}
.nrbox{{margin-top:4px;border-top:2px solid {GREY};padding-top:6px}}
.nrl{{font-size:35px;color:{MUTED};letter-spacing:-.6px}} .np{{margin-top:2px}}
.er.nr .en{{font-weight:400;color:{MUTED}}}
.er.nr{{position:relative}}
.note{{position:absolute;left:560px;top:50%;transform:translateY(-50%);font-size:35px;font-weight:400;color:{MUTED};letter-spacing:-.6px;white-space:nowrap}}"""
    return common + f"""
.title{{font-size:50px;letter-spacing:-1.3px}}
.blk{{padding:8px 20px 14px;margin:0 -20px}}
.blk.one{{background:{PINK}}} .blk.two{{background:#ece8df;margin-top:16px}}
.bh{{display:flex;align-items:baseline;gap:22px}} .bh .bgap{{margin-left:auto}}
.bname{{font-size:56px;font-weight:800;letter-spacing:-1.4px}} .one .bname{{color:{RED}}}
.bgap{{font-size:56px;font-weight:800;letter-spacing:-1.4px;white-space:nowrap}} .one .bgap{{color:{RED}}} .two .bgap{{color:{INK}}}
.bnote{{font-size:35px;color:{MUTED};letter-spacing:-.6px;white-space:nowrap}}
.bl{{margin-top:6px;white-space:nowrap;line-height:1.05}}
.bnum{{font-size:56px;font-weight:800;letter-spacing:-1.2px}} .inkt{{color:{INK}}}
.blab{{font-size:38px;font-weight:700;letter-spacing:-.6px}}
.bt{{position:relative;height:38px;margin-top:4px;background:rgba(0,0,0,.05)}}
.bar{{position:absolute;left:0;top:0;height:100%;display:block}}
.axb{{position:relative;height:44px}} .axt{{position:relative;height:100%}}
.strip{{margin-top:4px;border-top:2px solid {GREY};padding-top:8px}}
.stitle{{font-size:38px;font-weight:700;letter-spacing:-.6px}}
.st{{position:relative;height:132px}}
.sline{{position:absolute;left:0;right:0;top:64px;height:3px;background:{GREY};display:block}}
.zl{{position:absolute;top:41px;height:55px;width:2px;margin-left:-1px;background:{SOFT};display:block}}
.tick{{position:absolute;width:6px;height:26px;margin-left:-3px;display:block}} .tick.hi{{top:38px}} .tick.lo{{top:67px}}
.sl{{position:absolute;font-size:35px;font-weight:700;letter-spacing:-.6px;white-space:nowrap;line-height:1}}
.sl.up{{top:2px}} .sl.dn{{top:96px}}
.title2{{font-size:44px;letter-spacing:-1.1px}}
.sl[data-el="s.lab.first"]{{color:{RED};font-weight:800}} .sl[data-el="s.zero"]{{font-weight:400;color:{MUTED}}}"""


PLANT_JS = {
    'a:small': "document.querySelector('.counted').style.fontSize = '24px'",
    'a:margin': "document.querySelector('.kicker').style.marginLeft = '-60px'",
    'a:overlap': "document.querySelector('.foot').style.marginTop = '-200px'",
    'a:title_long': "document.querySelector('.title').style.fontSize = '120px'",
    'a:definition_moved': "document.querySelector('.draw').after(document.querySelector('.counted'))",
    'a:printed_85': "const e = document.querySelector('[data-el=\"r01.own.num\"]'); e.replaceChildren('86%')",
    'a:extra_text': "const e = document.querySelector('.counted').cloneNode(true); e.dataset.el = e.dataset.el + '.x'; document.querySelector('.counted').after(e)",
    'a:mark_more': "const m = document.querySelector('[data-mk]'); m.after(m.cloneNode(true))",
    'a:mark_less': "const m = [...document.querySelectorAll('[data-mk]')].pop(); m.remove()",
    'a:mark_color': "const m = document.querySelector('[data-mk=\"r03.mown\"]'); m.className = m.className.replace('ink', 'red')",
    'a:dot': "const d = document.querySelector('[data-mk=\"r01.mown\"]'); d.style.left = (parseFloat(d.style.left) + 3) + '%'",
    'a:label_on_dot': "const l = document.querySelector('.lab.up'); l.style.bottom = '10px'",
    'a:numeral_away': "document.querySelector('[data-el=\"r01.own.num\"]').parentElement.style.left = '8%'",
    'a:numeral_between': "document.querySelector('[data-el=\"r01.oth.num\"]').parentElement.style.left = '60%'",
    'a:track_short': "const t = document.querySelectorAll('[data-track]'), e = t[6]; e.style.flex = '0 0 ' + (e.getBoundingClientRect().width * 0.9) + 'px'",
    'b:small': "document.querySelector('.bnote').style.fontSize = '24px'",
    'b:overlap': "document.querySelector('.foot').style.marginTop = '-80px'",
    'b:printed_85': "const e = document.querySelector('[data-el=\"b1.own.num\"]'); e.replaceChildren('86%')",
    'b:middle_text': "const e = document.querySelector('[data-el=\"b2.name\"]'); e.replaceChildren('Broadcom')",
    'b:bar_scale': "document.querySelectorAll('.bt')[2].style.width = '80%'",
    'b:bar_len': "const b = document.querySelector('[data-mk=\"b1.own\"]'); b.style.width = (parseFloat(b.style.width) + 4) + '%'",
    'b:strip_swap': "const a = document.querySelector('[data-mk=\"s02\"]'), b = document.querySelector('[data-mk=\"s05\"]'), x = a.style.left; a.style.left = b.style.left; b.style.left = x",
    'b:mark_color': "const m = document.querySelector('[data-mk=\"s09\"]'); m.className = m.className.replace('ink', 'grey')",
    'b:ticks_together': "document.querySelectorAll('.tick.lo').forEach(t => { t.classList.replace('lo', 'hi') })",
    'b:mark_less': "document.querySelector('[data-mk=\"s07\"]').remove()",
    'b:label_other_side': "document.querySelector('[data-el=\"s.lab.low\"]').style.top = '96px'",
    'b:label_away': "const e = document.querySelector('[data-el=\"s.lab.low\"]'); e.style.left = (parseFloat(e.style.left) + 12) + '%'",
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
    const c = (el.closest('[data-box]') || el.parentElement).getBoundingClientRect();
    out.texts.push({el: el.dataset.el, fs: parseFloat(getComputedStyle(el).fontSize), lines: L, text: el.textContent, box: [c.left, c.right]});
  }
  for (const s of document.querySelectorAll('.nb')) out.nb.push({text: s.textContent, el: s.closest('[data-el]').dataset.el,
    parts: [...s.getClientRects()].filter(q => q.width > 0.5).length});
  for (const m of document.querySelectorAll('[data-mk]')) { const q = m.getBoundingClientRect(), tr = m.closest('[data-track]');
    const t = tr ? tr.getBoundingClientRect() : null, cs = getComputedStyle(m);
    out.marks.push({id: m.dataset.mk, color: (m.classList.contains('o') ? cs.borderTopColor : cs.backgroundColor), w: q.width, h: q.height,
      x0: q.left, x1: q.right, y0: q.top, y1: q.bottom, kind: tr ? tr.dataset.track : '', track: t ? [t.left, t.top, t.width, t.height] : null}); }
  const z = document.querySelector('.zl'); if (z) { const q = z.getBoundingClientRect(); out.zero = [q.left, q.right, q.top, q.bottom]; }
  out.tracks = [...document.querySelectorAll('[data-track]')].map(e => { const q = e.getBoundingClientRect(); return [e.dataset.track, q.left, q.width]; });
  return out;
}"""

FLOOR = 9
LINES = {'title': 3, 'title2': 2, 'deck': 1, 'counted': 2, 'foot': 5, 'read': 3}


def rgb(h):
    return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


NUM_AT = 5.0     # scale points: the centre of each printed share on card A lies within this of its own dot, and nearer its own dot than the other
APART = 2        # pixels of the 3000-pixel picture: every two strip marks of card B, and each mark and the zero line, are at least this far apart
JOIN = 16        # page pixels: a strip label of card B begins, ends or is centred within this of its own mark


def numerals_at_dots(m):
    """card A: 85% at the filled dot, 30% at the hollow dot (r01.own.num at r01.mown, r01.oth.num at r01.moth)"""
    tx = {t['el']: t for t in m['texts']}
    mk = {q['id']: q for q in m['marks']}
    if 'r01.own.num' not in tx:
        return []
    F, out = [], {}
    for num, own, other in (('r01.own.num', 'r01.mown', 'r01.moth'), ('r01.oth.num', 'r01.moth', 'r01.mown')):
        L = tx[num]['lines'] if num in tx else []
        if len(L) != 1 or own not in mk or other not in mk:
            F.append(f'numeral {num}: not drawn once beside its dots')
            continue
        c = (L[0]['x0'] + L[0]['x1']) / 2
        w = mk[own]['track'][2]
        d_own = abs(c - (mk[own]['x0'] + mk[own]['x1']) / 2) / w * 100
        d_oth = abs(c - (mk[other]['x0'] + mk[other]['x1']) / 2) / w * 100
        out[num] = (d_own, d_oth)
        if d_own > NUM_AT or d_own >= d_oth:
            F.append(f'numeral {num}: its centre is {d_own:.1f} scale points from its own dot and {d_oth:.1f} from the other')
    m['numerals'] = out
    return F


def strip_countable(m, want):
    """card B: the 16 strip marks can be told apart on the 3000-pixel picture (scale 2): no two touch, none touches the zero line"""
    tk = [q for q in m['marks'] if q['id'] in want and want[q['id']]['kind'] == 'tick']
    if not tk:
        return []
    F, s = [], 2
    box = lambda q: (q['x0'] * s, q['x1'] * s, q['y0'] * s, q['y1'] * s)  # noqa: E731

    def gap(a, b):
        return max(b[0] - a[1], a[0] - b[1], b[2] - a[3], a[2] - b[3])
    for i in range(len(tk)):
        for j in range(i + 1, len(tk)):
            g = gap(box(tk[i]), box(tk[j]))
            if g < APART:
                F.append(f'strip marks {tk[i]["id"]} / {tk[j]["id"]}: {g:.1f} px apart on the 3000-pixel picture, under {APART}')
    if 'zero' in m:
        z = tuple(v * s for v in m['zero'])
        F += [f'strip mark {q["id"]}: {gap(box(q), z):.1f} px from the zero line' for q in tk if gap(box(q), z) < APART]
    m['strip_min_gap'] = min(gap(box(a), box(b)) for a in tk for b in tk if a is not b)
    return F


def labels_at_marks(m, K):
    """card B: each of the four strip labels stands on its own mark's side of the line and begins, ends or is centred at that mark"""
    tx = {t['el']: t for t in m['texts']}
    if 's.lab.low' not in tx or 'zero' not in m:
        return []
    mk = {q['id']: q for q in m['marks']}
    ticks = [k['element_id'] for k in K if k['kind'] == 'tick']
    mid = next(k['element_id'] for k in K if k['kind'] == 'tick' and k['value'].startswith('ink '))
    line = (m['zero'][2] + m['zero'][3]) / 2
    F = []
    for lab, tick in (('s.lab.first', ticks[0]), ('s.lab.next', ticks[1]), ('s.lab.mid', mid), ('s.lab.low', ticks[-1])):
        if lab not in tx or tick not in mk or len(tx[lab]['lines']) != 1:
            F.append(f'strip label {lab}: not drawn once with its mark {tick}')
            continue
        L, q = tx[lab]['lines'][0], mk[tick]
        qx, qy = (q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2
        if ((L['y0'] + L['y1']) / 2 < line) != (qy < line):
            F.append(f'strip label {lab}: on the other side of the line from its mark {tick}')
        if min(abs(L['x0'] - qx), abs(L['x1'] - qx), abs((L['x0'] + L['x1']) / 2 - qx)) > JOIN:
            F.append(f'strip label {lab}: neither begins, ends nor is centred within {JOIN} px of its mark {tick}')
    return F


def faults_of(m, S, K, H):
    F, k390 = [], 390 / W
    order = [t['el'] for t in m['texts']]
    lead = [k for k in ('title', 'deck', 'title2') if k in order]
    if 'title' not in order or 'counted' not in order or order.index('counted') != order.index(lead[-1]) + 1 or order.index('counted') > 4:
        F.append('definition must follow the title (and the line under it) and precede the chart')
    for t in m['texts']:
        if t['fs'] * k390 + 1e-6 < FLOOR:
            F.append(f'size {t["el"]}: {t["fs"] * k390:.2f} px at 390, under {FLOOR}')
        for L in t['lines']:
            if L['x0'] < MARGIN - 0.5 or L['x1'] > W - MARGIN + 0.5 or L['y0'] < 14 or L['y1'] > H - 14:
                F.append(f'outside {t["el"]}')
            if L['x1'] > t['box'][1] + 1.5 or L['x0'] < t['box'][0] - 1.5:
                F.append(f'cut {t["el"]}: wider than its box')
    al = [(t['el'], dict(L, y0=L['y0'] + 0.2 * t['fs'], y1=L['y1'] - 0.03 * t['fs'])) for t in m['texts'] for L in t['lines']]
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            (a, A), (b, B) = al[i], al[j]
            if a != b and min(A['x1'], B['x1']) - max(A['x0'], B['x0']) > 1 and min(A['y1'], B['y1']) - max(A['y0'], B['y0']) > 4:
                F.append(f'overlap {a} / {b}')
    for q in m['marks']:
        for a, L in al:
            if min(q['x1'], L['x1']) - max(q['x0'], L['x0']) > 1 and min(q['y1'], L['y1']) - max(q['y0'], L['y0']) > 1:
                F.append(f'overlap mark {q["id"]} / {a}')
    for t in m['texts']:
        if t['el'] in LINES and len(t['lines']) > LINES[t['el']]:
            F.append(f'lines {t["el"]}: {len(t["lines"])}')
    F += [f'break inside "{s["text"]}" ({s["el"]})' for s in m['nb'] if s['parts'] != 1]
    got = {t['el']: t['text'] for t in m['texts']}
    F += [f'read-back {k}: not its row of elements.tsv' for k in sorted(set(S) | set(got)) if S.get(k) != got.get(k)]
    want = {k['element_id']: k for k in K}
    have = {}
    for q in m['marks']:
        have.setdefault(q['id'], []).append(q)
    for k in sorted(set(want) | set(have)):
        if len(have.get(k, [])) != 1 or k not in want:
            F.append(f'marks {k}: drawn {len(have.get(k, []))}, rows {1 if k in want else 0}')
    sizes = {}
    lo, hi = STRIP
    for k, qs in have.items():
        if k not in want or len(qs) != 1:
            continue
        q, e = qs[0], want[k]
        col, val = at(e['value'])
        if q['color'] != rgb(COL[col]):
            F.append(f'mark color {k}: {q["color"]} for {col}')
        x0, _, w0, _ = q['track']
        if e['kind'] == 'dot':
            sizes.setdefault('dot', set()).add((round(q['w'], 1), round(q['h'], 1)))
            if abs((q['x0'] + q['x1']) / 2 - (x0 + val / 100 * w0)) > 0.6:
                F.append(f'dot {k}: not at {e["value"]}')
        elif e['kind'] == 'bar':
            sizes.setdefault('bar', set()).add(round(q['h'], 1))
            if abs(q['x0'] - x0) > 0.6 or abs(q['w'] - val / 100 * w0) > 0.6:
                F.append(f'bar {k}: not from the left edge to {e["value"]}')
        elif e['kind'] == 'tick':
            sizes.setdefault('tick', set()).add((round(q['w'], 1), round(q['h'], 1)))
            if not lo <= val <= hi or abs((q['x0'] + q['x1']) / 2 - (x0 + (val - lo) / (hi - lo) * w0)) > 0.6:
                F.append(f'strip mark {k}: not at {e["value"]}')
    F += [f'mark size {k}: {sorted(v)}' for k, v in sizes.items() if len(v) > 1]
    tk = sorted((q['id'], (q['x0'] + q['x1']) / 2) for q in m['marks'] if q['id'] in want and want[q['id']]['kind'] == 'tick')
    xs = [x for _, x in tk]
    if any(xs[i] < xs[i + 1] for i in range(len(xs) - 1)):
        F.append('strip marks: not in the order of the ranked rows')
    for kind in sorted(set(x[0] for x in m['tracks'])):
        tr = [x for x in m['tracks'] if x[0] == kind]
        if max(x[2] for x in tr) - min(x[2] for x in tr) > 0.5 or max(x[1] for x in tr) - min(x[1] for x in tr) > 0.5:
            F.append(f'tracks {kind}: not one scale (left edges {sorted(set(round(x[1], 1) for x in tr))}, widths {sorted(set(round(x[2], 1) for x in tr))})')
    F += numerals_at_dots(m) + strip_countable(m, want) + labels_at_marks(m, K)
    if m['page'] != [W, H]:
        F.append(f'page scrolls to {m["page"]}')
    return F


def draw(fig, html, out, chrome, S, K, render=True, plant=''):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('build: Playwright for Python is not installed')
        sys.exit(3)
    if not Path(chrome).exists():
        print(f'build: no browser at {chrome}')
        sys.exit(3)
    H = HEIGHT[fig]
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        p = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        p.goto(Path(html).resolve().as_uri())
        p.evaluate('document.fonts.ready.then(() => true)')
        if plant:
            p.evaluate('() => { ' + PLANT_JS[plant] + ' }')
        m = p.evaluate(MEASURE_JS)
        F = faults_of(m, S, K, H)
        lay = ['element\tfont_px_on_the_page\tpx_at_390\tlines\tx\ty']
        lay += [f'{t["el"]}\t{t["fs"]}\t{t["fs"] * 390 / W:.2f}\t{len(t["lines"])}\t{t["lines"][0]["x0"]:.1f}\t{t["lines"][0]["y0"]:.1f}' for t in m['texts'] if t['lines']]
        (out / f'layout_{fig}.tsv').write_text('\n'.join(lay) + '\n', encoding='utf-8')
        if render:
            p.screenshot(path=str(out / (f'faulty_{fig}.png' if F else f'figure_{fig}.png')), full_page=False)
        b.close()
    return F, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    g = ap.add_mutually_exclusive_group()
    for o in ('--render', '--measure', '--html-only'):
        g.add_argument(o, action='store_true')
    ap.add_argument('--figure', default='both', choices=['a', 'b', 'both'])
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=[''] + sorted(PLANT_JS))
    a = ap.parse_args()
    figs = ['a', 'b'] if a.figure == 'both' else [a.figure]
    if a.plant:
        figs = [a.plant.split(':')[0]]
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for f in figs:
        for n in (f'figure_{f}.html', f'figure_{f}.png', f'layout_{f}.tsv'):
            if (out / n).exists():
                sys.exit(f'build: {n} exists')
    bad = 0
    for f in figs:
        S, K = load(f)
        (out / f'figure_{f}.html').write_text((page_a if f == 'a' else page_b)(S, K), encoding='utf-8')
        if a.html_only:
            print(f'build {f}: wrote figure_{f}.html ({len(S)} texts, {len(K)} marks); no browser opened')
            continue
        F, m = draw(f, out / f'figure_{f}.html', out, a.chrome, S, K, render=a.render, plant=a.plant)
        for x in F:
            print(f'FAULT {f}:', x)
        small = min(t['fs'] for t in m['texts'])
        print(f'build {f}: {"FAIL" if F else "PASS"} ({len(m["texts"])} texts read back, {len(m["marks"])} marks; at 390 pixels wide the smallest text is {small * 390 / W:.2f} px'
              + ''.join(f'; {n} centred {v[0]:.2f} scale points from its own dot ({v[1]:.2f} from the other)' for n, v in sorted(m.get('numerals', {}).items()))
              + (f'; the closest two strip marks {m["strip_min_gap"]:.1f} px apart on the 3000-pixel picture' if 'strip_min_gap' in m else '')
              + (f'; figure_{f}.png written)' if a.render and not F else ')'))
        bad += bool(F)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
