"""Lays out the square figure as one HTML page 1500 by 1500 pixels (3000 by 3000 at device scale 2): the headline, the sub-head, a key of
one line, then two panels of rows (House left, Senate right; same width, row height and scale), then a foot of four lines. The panels take
the height that is left, and every row of both panels is one share of it (23 shares: 22 rows and the medians' row), so the Senate's rows
are as high as the House's. Every string comes from elements.tsv and every mark's place from record.tsv. The page carries a small script
that, once the fonts are loaded, writes into the page the place of every string's lines and of every mark (used to test sizes and to draw
a plan without words).
Usage (from build.py or a test): import layout; layout.page(folder, fonts_dir) returns the HTML text."""
import re
from base64 import b64encode
from pathlib import Path

PAPER, INK, GREY = '#F7F6F2', '#1B1B1B', '#555555'
COL = {'House': '#C98A0A', 'Senate': '#6A4FE0'}
LIGHT = {'House': '#EBD3A3', 'Senate': '#CDC3F4'}
RED, KEYC = '#D0021B', '#8A8780'
BAR_FLOOR = 6               # a bar shorter than 6 pixels is drawn 6 pixels long, on its own side of the 1.0 line
TOP_ROW = 'IF00'            # the one row whose bar is drawn in red (the page's only red mark)
SCALE_MAX = 2.3
W = H = 1500
PAD_X, PAD_TOP, PAD_BOTTOM = 40, 30, 24
COLW, GAP = 700, 20
CELLS = (258, 98, 232, 70, 42)   # name, members with a gift, scale, the multiple, named bills
TRACKS = 23                      # 22 House rows and the medians' row
# The headline's line height, 1.12 of its type size: it keeps at least 6 clear pixel rows of the 3000-pixel picture between a descender
# of the first line and the capitals of the second.
H1_LINE_HEIGHT = 1.12


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# Never broken across two lines: a dollar amount, "X of Y" (and "X of the Y"), a date, a bill number, a quarter, "1.0 = ... a member".
WHOLE = re.compile(r'\b1\.0 = (?:average )?\$[0-9,]+ a member|\$[0-9][0-9,]*(?: a member)?|\b[0-9]+ of (?:the )?[0-9]+\b|\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Oct|Nov|Dec)\. [0-9]+(?: and [0-9]+)?, [0-9]{4}'
                   r'|\b(?:H\.R\.|S\.) [0-9]+|\b20[0-9]{2} Q[1-4]\b|\bmedian [0-9.]+ against [0-9.]+')


def keep_whole(text):
    """Each piece WHOLE matches stands in a span that does not break; the page's script counts the lines each such span takes."""
    return WHOLE.sub(lambda m: f'<span class="nb" data-nb="1">{m.group(0)}</span>', text)


class Page:
    def __init__(self, F):
        self.rec = {r['id']: r for r in tsv(F / 'record.tsv')}
        self.el = {r['element_id']: r for r in tsv(F / 'elements.tsv') if r['drawn'] == 'yes'}
        self.G = tsv(F / 'record' / 'gifts_by_committee.tsv')

    def s(self, i, cls='', style='', tag='div'):
        e = self.el[i]
        return f'<{tag} data-s="{i}" class="{cls}" style="font-size:{e["size_px_on_1500"]}px;{style}">{keep_whole(esc(e["text"]))}</{tag}>'

    def v(self, i):
        return float(self.rec[i]['value'])

    def rows_of(self, ch):
        sub = [g for g in self.G if g['chamber'] == ch]
        return sorted(sub, key=lambda g: int(self.rec[g['code'] + '.rank']['value']))


def face(fonts, family, name, weight, fmt):
    """One font, written into the page whole (base64), so the page reads no file but itself."""
    b = b64encode((Path(fonts) / name).read_bytes()).decode()
    return f"@font-face{{font-family:{family};src:url(data:font/{fmt};base64,{b}) format('{'opentype' if fmt == 'otf' else 'truetype'}');font-weight:{weight};font-display:block}}"


def css(fonts):
    cols = ' '.join(f'{c}px' for c in CELLS)
    faces = '\n'.join(face(fonts, *x) for x in (('Inter', 'Inter-Regular.otf', 400, 'otf'), ('Inter', 'Inter-SemiBold.otf', 600, 'otf'),
                                                 ('Inter', 'Inter-Bold.otf', 700, 'otf'), ('NotoSerif', 'NotoSerif-Bold.ttf', 700, 'ttf')))
    return faces + f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:{PAPER};width:{W}px;font-family:Inter;color:{INK}}}
.page{{width:{W}px;height:{H}px;padding:{PAD_TOP}px {PAD_X}px {PAD_BOTTOM}px {PAD_X}px;display:flex;flex-direction:column}}
.h1{{font-family:NotoSerif;font-weight:700;line-height:{H1_LINE_HEIGHT}}}
.sub{{color:#2E2E2E;line-height:1.22;margin-top:12px}}
.keys{{display:flex;flex-wrap:nowrap;gap:0 30px;margin-top:14px;align-items:center;white-space:nowrap}}
.k{{display:flex;align-items:center;gap:8px;line-height:1.2;color:#333}}
.panels{{flex:1 1 auto;min-height:0;display:grid;grid-template-columns:{COLW}px {COLW}px;column-gap:{GAP}px;margin-top:12px}}
.panel{{display:flex;flex-direction:column;min-height:0}}
.ph{{font-weight:700;line-height:1.2;padding-bottom:5px;border-bottom:3px solid;white-space:nowrap}}
.rows{{flex:1 1 auto;min-height:0;position:relative;display:grid;grid-template-rows:repeat({TRACKS},1fr);margin-top:4px}}
.row{{display:grid;grid-template-columns:{cols};align-items:center;border-bottom:1px solid #E4E2DC;min-height:0}}
.mrow{{display:grid;grid-template-columns:{cols};align-items:center;min-height:0}}
.nm{{line-height:1.1;font-weight:600;white-space:nowrap}}
.wg{{line-height:1.1;color:#333;white-space:nowrap}}
.sc{{position:relative;height:100%}}
.mu{{font-weight:700;text-align:right;line-height:1;padding-right:4px;white-space:nowrap}}
.bd{{position:relative;height:100%}}
.ml{{line-height:1;color:{GREY};white-space:nowrap}}
.foot{{margin-top:10px;padding-top:6px;border-top:2px solid #D8D6D0}}
.fl{{line-height:1.22;color:{GREY};white-space:nowrap}}
.fc{{line-height:1.22;color:{INK};font-weight:600;white-space:nowrap}}
.nb{{white-space:nowrap}}
"""


MEASURE_JS = """
document.fonts.ready.then(() => {
  const out = {strings: [], marks: [], width: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight};
  document.querySelectorAll('[data-s]').forEach(el => {
    const r = document.createRange(); r.selectNodeContents(el);
    const lines = [];
    for (const q of r.getClientRects()) {
      const last = lines[lines.length - 1];
      if (last && Math.abs(last.top - q.top) < 2) { last.right = Math.max(last.right, q.right); last.left = Math.min(last.left, q.left);
        last.bottom = Math.max(last.bottom, q.bottom); }
      else lines.push({left: q.left, top: q.top, right: q.right, bottom: q.bottom});
    }
    const b = el.getBoundingClientRect();
    const cell = el.parentElement.closest('[data-cell]');
    const c = cell ? cell.getBoundingClientRect() : null;
    out.strings.push({id: el.dataset.s, font: parseFloat(getComputedStyle(el).fontSize), lines: lines,
      box: {left: b.left, top: b.top, right: b.right, bottom: b.bottom}, cell: c ? {left: c.left, top: c.top, right: c.right, bottom: c.bottom} : null,
      nowrap: el.dataset.nowrap === '1', color: getComputedStyle(el).color,
      whole: [...el.querySelectorAll('[data-nb]')].map(sp => ({text: sp.textContent, lines: new Set([...sp.getClientRects()].map(q => Math.round(q.top))).size}))});
  });
  document.querySelectorAll('[data-m]').forEach(el => {
    const b = el.getBoundingClientRect(); const st = getComputedStyle(el);
    out.marks.push({id: el.dataset.m, left: b.left, top: b.top, width: b.width, height: b.height, bg: st.backgroundColor,
      border: st.borderTopWidth + ' ' + st.borderTopStyle + ' ' + st.borderTopColor, radius: st.borderTopLeftRadius});
  });
  const pre = document.createElement('pre'); pre.id = 'measured'; pre.style.display = 'none';
  pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
});
"""


def x_of(v, width=CELLS[2]):
    return min(v, SCALE_MAX) / SCALE_MAX * width


def panel(P, ch):
    k = ch[0]
    col = COL[ch]
    h = [f'<div class="panel">{P.s("panel." + k, "ph", f"border-color:{col}")}', f'<div class="rows" data-m="rows.{k}">']
    for g in P.rows_of(ch):
        c = g['code']
        m, wo, named = P.v(f'{c}.mult'), P.v(f'{c}.wo3'), int(P.v(f'{c}.named'))
        top = c == TOP_ROW
        bc = RED if top else col
        # every bar begins at the 1.0 line and runs to its multiple on its own side; a bar shorter than the floor is drawn the floor's
        # length from the line, on its own side (a hollow bar's two borders are the floor's width)
        x0 = x_of(1.0)
        w = max(abs(x_of(m) - x0), BAR_FLOOR)
        left = x0 if m >= 1.0 else x0 - w
        fill = f'background:{bc}' if named else f'background:transparent;border:3px solid {bc}'
        marks = (f'<div data-m="bar.{c}" style="position:absolute;left:{left:.1f}px;width:{w:.1f}px;top:calc(50% - 8px);height:16px;'
                 f'{fill}"></div>')
        if m > 1.0:
            lc = LIGHT[ch]   # the light mark keeps its chamber's colour on every row: the one red mark is the top row's bar
            marks += (f'<div data-m="wo3.{c}" style="position:absolute;left:{x_of(wo) - 8:.1f}px;top:calc(50% - 8px);width:16px;height:16px;'
                      f'border-radius:50%;background:{lc}"></div>')
        badge = (f'<div data-m="badge.{c}" style="position:absolute;left:6px;top:calc(50% - 16px);width:32px;height:32px;border-radius:50%;'
                 f'background:{col};display:flex;align-items:center;justify-content:center">'
                 + P.s(f'r.{c}.badge', '', 'color:#fff;font-weight:700;line-height:1') + '</div>') if named else \
            (f'<div data-m="hollow.{c}" style="position:absolute;left:9px;top:calc(50% - 13px);width:26px;height:26px;border-radius:50%;'
             f'border:3px solid {col}"></div>')
        mu_style = f'color:{INK}' if not top else 'color:#1B1B1B'
        h.append(f'<div class="row" data-cell="1">{P.s(f"r.{c}.name", "nm")}{P.s(f"r.{c}.with", "wg")}'
                 f'<div class="sc">{marks}</div>{P.s(f"r.{c}.mult", "mu", mu_style)}<div class="bd">{badge}</div></div>')
    mw, mo = P.v(f'BR.{k}.med_with'), P.v(f'BR.{k}.med_without')
    xw, xo = x_of(mw), x_of(mo)
    # the label of the larger median stands right of its tick, the other's left of its tick, so two medians close together never collide;
    # the hollow tick is drawn over the 1.0 line, filled with the paper, so a median at 1.00 stays in sight
    def lab(i, x, right):
        side = f'left:{x + 9:.1f}px' if right else f'right:{CELLS[2] - x + 9:.1f}px'
        return f'<div style="position:absolute;{side};top:calc(50% - 12px)">{P.s(i, "ml")}</div>'
    ticks = (f'<div data-m="medtick.{k}.with" style="position:absolute;left:{xw - 3:.1f}px;top:calc(50% - 15px);width:6px;height:15px;background:{col}"></div>'
             f'<div data-m="medtick.{k}.without" style="position:absolute;left:{xo - 3:.1f}px;top:50%;width:6px;height:15px;background:{PAPER};z-index:1;'
             f'border:2px solid {col}"></div>'
             + lab(f'med.{k}.with', xw, mw > mo) + lab(f'med.{k}.without', xo, mo >= mw))
    h.append(f'<div class="mrow" data-cell="1">{P.s(f"med.{k}", "ml")}<div></div><div class="sc">{ticks}</div><div></div><div></div></div>')
    x1 = CELLS[0] + CELLS[1] + x_of(1.0)
    h.append(f'<div data-m="line1.{k}" style="position:absolute;left:{x1 - 1.5:.1f}px;top:0;width:3px;bottom:0;background:#444"></div>')
    h.append('</div></div>')
    return '\n'.join(h)


def page(F, fonts):
    F = Path(F)
    P = Page(F)
    sw = lambda i, st: f'<div data-m="{i}" style="{st}"></div>'
    keys = [f'<div class="k">{sw("key.bar", f"width:34px;height:16px;background:{KEYC}")}'
            f'{sw("key.badge", f"width:28px;height:28px;border-radius:50%;background:{KEYC}")}{P.s("key.filled")}</div>',
            f'<div class="k">{sw("key.hbar", f"width:34px;height:16px;border:3px solid {KEYC}")}'
            f'{sw("key.hbadge", f"width:24px;height:24px;border-radius:50%;border:3px solid {KEYC}")}{P.s("key.hollow")}</div>',
            f'<div class="k">{sw("key.light", "width:16px;height:16px;border-radius:50%;background:#D3D0C8")}{P.s("key.light")}</div>',
            f'<div class="k">{P.s("key.with")}</div>']
    body = f'<div class="panels">{panel(P, "House")}{panel(P, "Senate")}</div>'
    foot = ''.join(P.s(i, 'fc' if i == 'f.cautions' else 'fl') for i in ('f.cautions', 'f.roster', 'f.bills', 'f.notice'))
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css(fonts)}</style></head><body><div class="page">'
            f'{P.s("h1", "h1")}{P.s("sub", "sub")}<div class="keys">{"".join(keys)}</div>'
            f'{body}<div class="foot">{foot}</div></div><script>{MEASURE_JS}</script></body></html>')
