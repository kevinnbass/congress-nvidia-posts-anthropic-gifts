#!/usr/bin/env python3
"""Draws the House Intelligence grid (figure) and the same grid with each member's dollars (figure_amounts) as HTML pages
from record.tsv and the seat table record/hpsci_panel_dec10.tsv, and writes the table of every text drawn on each.

Writes into --outdir: figure.html and elements.tsv (the grid), figure_amounts.html and elements_amounts.tsv (the dollars).
Every visible text is a <span data-el="id">; build/check.py reads them back. With --render it also renders each page with
a Chromium browser through Playwright at 430 css px wide and scale 3 (1290 px) to figure.png and figure_amounts.png. For the
render the page is served to the browser from one made-up address, http://figure.invalid/, with the fonts under it from
build/fonts/ (the stylesheet names them as fonts/...); the script stops if any of the six fonts is not loaded.

Usage: python3 -I -B build/build.py --record FILE --outdir DIR [--render [--chrome PATH]]      (refuses existing output files)
--chrome names the browser program (default: the Chromium that Playwright installs).
Prints one line per page: the page, its element count, and, when rendered, the picture's size and the browser's version."""
import argparse, csv, html, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = ROOT / 'record' / 'hpsci_panel_dec10.tsv'
CSS = (HERE / 'card_style.css').read_text(encoding='utf-8')
FONTS = HERE / 'fonts'
esc = html.escape
CH = (('E', 'E_employees_usd'), ('P', 'P_anthropac_usd'), ('L', 'L_lobbyists_usd'))
N_PAGES = 2            # the grid and the amounts picture

def usd(v):
    v = float(v or 0)
    return f'${v:,.0f}' if abs(v - round(v)) < 0.005 else f'${v:,.2f}'

ARGS = None

def load_record():
    with open(ARGS.record, encoding='utf-8', newline='') as fh:
        return {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}

def load_table():
    lines = TABLE.read_text(encoding='utf-8').split('\n')        # plain tab-separated text: no quoting
    head = lines[0].split('\t')
    rows = [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]
    for i, r in enumerate(rows, 2):
        r['_line'] = i                                   # line number in the TSV (header is line 1)
    return rows

REC = None

def P(i):
    """Printed text of a record row (numbers formatted as recorded; templates filled)."""
    r = REC[i]
    return fill(r['value']) if r['kind'] == 'template' else r['printed']

def fill(t, **extra):
    def sub(m):
        k = m.group(1)
        return str(extra[k]) if k in extra else P(k)
    return re.sub(r'\{(\w+)\}', sub, t)

EXTRA = """
.sub{font-size:11.6px;color:#4A4843;line-height:1.42;margin-top:7px}
.side{display:flex;justify-content:space-between;align-items:baseline;font-size:8.6px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#77736A;margin:10px 0 5px;padding-bottom:3px;border-bottom:1px solid #E1DCD0}
.side+.dais{margin-top:0}
.dais{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}
.seat{border:1px solid #E9C9BB;border-radius:6px;padding:4px 6px 5px;background:#F8ECE6;display:flex;flex-direction:column}
.seat.off{background:#FFFFFF;border:1px dashed #A9A396}
.seat.nc{background:repeating-linear-gradient(135deg,#ECE9E1 0 2px,#FAF9F5 2px 6px);border:1px solid #D9D4C7}
.seat .o{font-size:7.6px;color:#77736A;font-weight:600;letter-spacing:.3px}
.seat .gv{font-size:8.4px;color:#4A4843;font-weight:500;line-height:1.15;margin-top:1px}
.seat .nm{font-size:11px;font-weight:700;line-height:1.12;letter-spacing:-.15px}
.seat.off .nm{color:#4A4843}
.seat.nc .nm,.seat.nc .gv{color:#77736A}
.seat .tt{font-size:7.1px;letter-spacing:.6px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:2px}
.seat .vx{font-size:7.4px;color:#4A4843;line-height:1.25;margin-top:1px}
.seat .tag{font-size:7.6px;font-weight:600;color:#4A4843;margin-top:auto;padding-top:4px;line-height:1.25}
.sqs{display:flex;gap:2px;margin-top:auto;padding-top:4px}
.sq{width:13px;height:13px;border-radius:2.5px;font-size:8px;font-weight:700;line-height:11.5px;text-align:center;border:1px solid #D9D4C7;color:#C9C3B5;background:#fff}
.sq.f{background:#C96442;border-color:#C96442;color:#fff}
.key{font-size:9.6px;color:#4A4843;line-height:1.5;margin-top:9px}
.key .sq{display:inline-block;vertical-align:-2.5px;margin:0 2px 0 6px} .key .sq:first-child{margin-left:0}
.tri{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:9px;margin-top:13px}
.tri .t{border-top:2px solid #C96442;padding-top:5px}
.tri .v{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20px;letter-spacing:-.4px;line-height:1.1}
.tri .d{font-size:10px;color:#4A4843;line-height:1.3;margin-top:2px}
.amts{display:grid;grid-template-columns:12px 1fr;gap:1px 4px;align-items:center;margin-top:auto;padding-top:4px}
.amts .sq{width:12px;height:12px;font-size:7.6px;line-height:10.5px}
.amts .av{font-size:9.4px;font-weight:700;text-align:right;white-space:nowrap}
.amts .av.z{color:#A9A396;font-weight:500}
.pts{margin-top:12px}
.pts li{font-size:11.4px;line-height:1.4;padding:7px 0 6px 15px}
.pts li:before{top:12px}
.note{margin-top:6px}
"""

class Fig:
    """Collects elements as the HTML is written: one span per text, one row per element."""
    def __init__(self, name):
        self.name, self.rows = name, []
    def el(self, i, kind, text, source, tile=None):
        assert all(r['element_id'] != i for r in self.rows), i
        row = dict(element_id=i, kind=kind, text=text, source=source)
        row.update(tile or {})
        self.rows.append(row)
        return f'<span data-el="{esc(i)}">{esc(text)}</span>'

def tile_cols(r):
    d = dict(side=r['side'], seat=r['seat_on_clerk_page'], member=r['member'], party=r['party'], state=r['state'], title=r['title'], table_row=str(r['_line']))
    for k, c in CH:
        d[k] = r[k]
        d[f'{k}_usd'] = r[c]
    return d

def tile(F, r, amounts=False):
    """One member tile. Counted tiles carry three badges; the delegate and the vacancy carry none."""
    f = lambda x: float(x or 0)
    tid = f"{'maj' if r['side'] == 'majority' else 'min'}{int(r['seat_on_clerk_page']):02d}"
    tc = tile_cols(r)
    src = f"table line {r['_line']}"
    seatnum = r['seat_on_clerk_page']
    if r['member'].startswith('Vacancy'):
        return (f'<div class="seat nc" data-tile="{tid}" data-kind="vacancy"><div class="o">{F.el(tid + ".o", "seat", seatnum, src + " seat_on_clerk_page", tc)}</div>'
                f'<div class="nm">{F.el(tid + ".nm", "label", P("T_VACANCY_NAME"), "T_VACANCY_NAME", tc)}</div>'
                f'<div class="vx">{F.el(tid + ".vx", "text", P("VACANCY"), "VACANCY (" + src + " member)", tc)}</div></div>')
    given, _sp, sur = r['member'].rpartition(' ')
    o = F.el(tid + '.o', 'seat', f"{seatnum} · {r['party']}-{r['state']}", src + ' seat_on_clerk_page, party, state', tc)
    gv = F.el(tid + '.gv', 'name', given, src + ' member (before the last space)', tc)
    nm = F.el(tid + '.nm', 'name', sur, src + ' member (last word)', tc)
    tt = f'<div class="tt">{F.el(tid + ".tt", "title", r["title"], src + " title", tc)}</div>' if r['title'] else ''
    if r['in_study'] != 'yes':
        tag = F.el(tid + '.tag', 'label', P('T_DELEGATE_TAG'), 'T_DELEGATE_TAG (' + src + ' in_study)', tc)
        return (f'<div class="seat nc" data-tile="{tid}" data-kind="delegate"><div class="o">{o}</div><div class="gv">{gv}</div><div class="nm">{nm}</div>{tt}'
                f'<div class="tag">{tag}</div></div>')
    anyf = any(f(r[c]) > 0 for _k, c in CH)
    if amounts:
        cells = ''
        for k, c in CH:
            on = f(r[c]) > 0
            cells += (f'<div class="sq{" f" if on else ""}" data-badge="{k}">{F.el(f"{tid}.{k}", "badge", k, f"{src} {k} ({r[k]}); {c} {r[c]}", tc)}</div>'
                      f'<div class="av{"" if on else " z"}">{F.el(f"{tid}.{k}$", "amount", usd(r[c]), f"{src} {c}", tc)}</div>')
        body = f'<div class="amts">{cells}</div>'
    else:
        sq = ''
        for k, c in CH:
            on = f(r[c]) > 0
            sq += f'<div class="sq{" f" if on else ""}" data-badge="{k}">{F.el(f"{tid}.{k}", "badge", k, f"{src} {k} ({r[k]}); {c} {r[c]}", tc)}</div>'
        body = f'<div class="sqs">{sq}</div>'
    return (f'<div class="seat{"" if anyf else " off"}" data-tile="{tid}" data-kind="member"><div class="o">{o}</div><div class="gv">{gv}</div><div class="nm">{nm}</div>{tt}{body}</div>')

def page(name, amounts):
    F = Fig(name)
    t = load_table()
    pg = 1 if not amounts else 2
    mast = (f'<div class="mast">{F.el("mast", "kicker", P("T_MAST"), "T_MAST")}'
            + (f'<span class="pg">{F.el("mast_pg", "page", f"{pg} / {N_PAGES}", "page of the set")}</span>' if N_PAGES > 1 else '') + '</div>')
    if amounts:
        head = F.el('ph_kicker', 'kicker', P('A_PH_KICKER'), 'A_PH_KICKER')
        h2 = F.el('headline', 'headline', P('A_HEADLINE'), 'A_HEADLINE')
        sub = F.el('sub', 'subtitle', P('A_SUB'), 'A_SUB <- N_VOTING; Q_ROSTER_SOURCE; Q_MONEY_DATE')
    else:
        head = F.el('ph_kicker', 'kicker', P('T_PH_KICKER'), 'T_PH_KICKER')
        h2 = F.el('headline', 'headline', P('T_HEADLINE'), 'T_HEADLINE <- N_ANY; N_VOTING')
        sub = F.el('sub', 'subtitle', P('T_SUB'), 'T_SUB <- Q_EVENT_WHEN; Q_EVENT_WITNESS; Q_ROSTER_SOURCE; Q_MONEY_DATE')
    blocks = ''
    for side, lab in (('majority', 'T_SIDE_MAJ'), ('minority', 'T_SIDE_MIN')):
        rows = sorted((r for r in t if r['side'] == side), key=lambda r: int(r['seat_on_clerk_page']))
        blocks += f'<div class="side">{F.el("side_" + side[:3], "label", P(lab), lab)}</div><div class="dais" data-side="{side}">' + ''.join(tile(F, r, amounts) for r in rows) + '</div>'
    key = '' if amounts else (f'<div class="key"><span class="sq f">{F.el("key.E", "badge", "E", "legend")}</span>{F.el("key.E.t", "legend", P("Q_LEG_E"), "Q_LEG_E")} '
           f'<span class="sq f">{F.el("key.P", "badge", "P", "legend")}</span>{F.el("key.P.t", "legend", P("Q_LEG_P"), "Q_LEG_P")} '
           f'<span class="sq f">{F.el("key.L", "badge", "L", "legend")}</span>{F.el("key.L.t", "legend", P("Q_LEG_L"), "Q_LEG_L")} '
           f'{F.el("key.filled", "legend", P("Q_LEG_FILLED"), "Q_LEG_FILLED")} {F.el("key.extra", "legend", P("T_LEGEND_EXTRA"), "T_LEGEND_EXTRA")}</div>')
    tri = ''
    for k, lab in (('E', 'Q_TRI_E'), ('P', 'Q_TRI_P'), ('L', 'Q_TRI_L')):
        tri += (f'<div class="t"><div class="v">{F.el(f"tri.{k}.v", "number", P(f"{k}_SUM"), f"{k}_SUM")}</div>'
                f'<div class="d">{F.el(f"tri.{k}.d", "label", P(lab), lab)}<br>{F.el(f"tri.{k}.to", "count", fill(REC["T_TRI_TO"]["value"], n=P(f"{k}_N")), f"T_TRI_TO <- {k}_N; N_VOTING")}</div></div>')
    pts = '' if amounts else (f'<ul class="pts"><li><b>{F.el("none.label", "label", P("Q_NONE_LABEL"), "Q_NONE_LABEL")}</b> {F.el("none.names", "names", P("NONE_NAMES") + ".", "NONE_NAMES")}</li></ul>')
    foot = (f'<div class="foot"><b>{F.el("fair", "foot", P("Q_FAIR"), "Q_FAIR")}</b><br>'
            f'{F.el("sources", "sources", P("T_FOOT_SOURCES"), "T_FOOT_SOURCES <- Q_ROSTER_DAY; Q_MONEY_DATE; Q_REPO; T_BUILT; Q_STUDY_DRAFT")}</div>')
    body = blocks + key + f'<div class="tri">{tri}</div>' + pts + foot
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
           f'{mast}<div class="ph"><div class="k">{head}</div><h2>{h2}</h2></div><div class="sub">{sub}</div>{body}</body></html>')
    return doc, F

FONT_FILES = ('Inter-Regular.otf', 'Inter-Medium.otf', 'Inter-SemiBold.otf', 'Inter-Bold.otf', 'NotoSerif-Regular.ttf', 'NotoSerif-Bold.ttf')
FACES = ('400 12px "Inter"', '500 12px "Inter"', '600 12px "Inter"', '700 12px "Inter"', '400 12px "Noto Serif"', '700 12px "Noto Serif"')


def render(html_path, png_path, width=430, scale=3):
    from playwright.sync_api import sync_playwright
    served = []

    def serve(route):
        name = route.request.url.rsplit('/', 1)[1]
        if route.request.url == 'http://figure.invalid/' + html_path.name:
            route.fulfill(body=html_path.read_bytes(), content_type='text/html; charset=utf-8')
        elif name in FONT_FILES and route.request.url == 'http://figure.invalid/fonts/' + name:
            served.append(name)
            route.fulfill(path=str(FONTS / name))
        else:
            route.abort()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=ARGS.chrome, args=['--disable-crash-reporter']) if ARGS.chrome else pw.chromium.launch()
        pg = b.new_page(viewport={'width': width, 'height': 900}, device_scale_factor=scale)
        pg.route('**/*', serve)
        pg.goto('http://figure.invalid/' + html_path.name, wait_until='networkidle')
        loaded = pg.evaluate('async (faces) => { for (const f of faces) await document.fonts.load(f); await document.fonts.ready; '
                             'return faces.filter(f => document.fonts.check(f)).length; }', list(FACES))
        if loaded != len(FACES) or sorted(set(served)) != sorted(FONT_FILES):
            raise RuntimeError(f'fonts not loaded: {loaded} of {len(FACES)} faces; served {sorted(set(served))}')
        m = pg.evaluate('({w: document.documentElement.scrollWidth, bh: Math.ceil(document.body.getBoundingClientRect().height)})')
        if m['w'] > width:
            raise RuntimeError(f'sideways overflow {m}')
        # every tile's text must fit inside its tile (no clipped or spilling names)
        spill = pg.evaluate("""() => [...document.querySelectorAll('[data-tile] span[data-el]')].filter(s => {
            const t = s.closest('[data-tile]').getBoundingClientRect(), r = s.getBoundingClientRect();
            return r.right > t.right - 1 || r.left < t.left + 1; }).map(s => s.dataset.el)""")
        if spill:
            raise RuntimeError(f'text spills out of its tile: {spill}')
        pg.set_viewport_size({'width': width, 'height': m['bh']})
        pg.screenshot(path=str(png_path), clip={'x': 0, 'y': 0, 'width': width, 'height': m['bh']})
        version = b.version
        b.close()
    from PIL import Image
    return Image.open(png_path).size + (version,)

COLS = ['element_id', 'kind', 'text', 'source', 'side', 'seat', 'member', 'party', 'state', 'title', 'E', 'E_usd', 'P', 'P_usd', 'L', 'L_usd', 'table_row']

def build(name):
    amounts = name == 'grid_amounts'
    out = pathlib.Path(ARGS.outdir)
    out.mkdir(parents=True, exist_ok=True)
    stem = 'figure_amounts' if amounts else 'figure'
    doc, F = page(name, amounts)
    with open(out / f'{stem}.html', 'x', encoding='utf-8') as fh:
        fh.write(doc)
    el_name = 'elements_amounts.tsv' if amounts else 'elements.tsv'
    with open(out / el_name, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(COLS)
        for r in F.rows:
            w.writerow([r.get(c, '') for c in COLS])
    size = ''
    if ARGS.render:
        png = out / f'{stem}.png'
        assert not png.exists(), png
        size = '; picture %dx%d; browser %s' % render(out / f'{stem}.html', png)
    print(f'{stem}: elements {len(F.rows)}{size}')
    return F


def main():
    global ARGS, REC
    ap = argparse.ArgumentParser()
    ap.add_argument('--record', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    ARGS = ap.parse_args()
    REC = load_record()
    for n in ('grid', 'grid_amounts'):
        build(n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
