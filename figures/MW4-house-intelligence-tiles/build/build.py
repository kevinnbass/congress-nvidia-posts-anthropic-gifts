#!/usr/bin/env python3
"""Draws the House Intelligence tiles card, 3000 by 3000 pixels, in two forms with the same elements: light (figure) and
dark (figure_dark). Every name, State, title, amount, count and sum is read from record/hpsci_panel_dec10.tsv and
record.tsv; every other text from record.tsv and record/tiles_text.tsv.

Writes into --outdir: figure.html, figure_dark.html, elements.tsv, elements_dark.tsv; with --render also figure.png,
figure_dark.png and layout.tsv, layout_dark.tsv (every drawn text's box, type size and colours, and every tile's box and
fill, measured in the rendered page; a text's box is each of its lines' boxes: the line height the stylesheet sets,
centred on the glyphs' content area). With --badges the tiles carry three filled or empty badges in place of amounts
(the fallback form; file names gain _badges).

The page is given to a Chromium browser through Playwright with set_content and the fonts of build/fonts/ as data
addresses, so no network and no file address is opened; the script stops if a font face does not load.

Usage: python3 -I -B build/build.py --outdir DIR [--render [--chrome PATH]] [--badges]   (refuses existing output files)
--chrome names the browser program (default: the Chromium that Playwright installs).
Prints one line per form: the form, its element count, and, when rendered, the picture's size and the browser's version."""
import argparse, base64, csv, html, os, pathlib, re, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = ROOT / 'record' / 'hpsci_panel_dec10.tsv'
RECORD = ROOT / 'record.tsv'
TEXTS = ROOT / 'record' / 'tiles_text.tsv'
FONTS = HERE / 'fonts'
FONT_FILES = (('Inter-Medium.otf', 500), ('Inter-SemiBold.otf', 600), ('Inter-Bold.otf', 700))
SIZE = 3000
esc = html.escape
CH = (('E', 'E_employees_usd'), ('P', 'P_anthropac_usd'), ('L', 'L_lobbyists_usd'))
BREAK = {'Krishnamoorthi': 'Krishna­moorthi'}   # a soft hyphen: the name breaks only where it does not fit a tile

# The two forms: one geometry, one red (build/check.py measures the contrast of every drawn text)
FORMS = {
    'light': dict(ground='#F6F4EF', ink='#141414', grey='#5C5850', line='#8C877D', red='#C8102E', on_red='#FFFFFF', rule='#D6D1C6', tile_h='404px'),
    'dark': dict(ground='#111214', ink='#FFFFFF', grey='#A9A9A9', line='#7A7A7A', red='#C8102E', on_red='#FFFFFF', rule='#3A3B3F', tile_h='404px'),
}


def usd(v):
    """As the amounts picture of figures/MW2-house-intelligence prints a cell: whole dollars where none, cents where any."""
    v = float(v or 0)
    return f'${v:,.0f}' if abs(v - round(v)) < 0.005 else f'${v:,.2f}'


def usd2(v):
    return f'${float(v):,.2f}'


def load_table():
    lines = TABLE.read_text(encoding='utf-8').split('\n')       # plain tab-separated text: no quoting
    head = lines[0].split('\t')
    rows = [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]
    for i, r in enumerate(rows, 2):
        r['_line'] = i
    return rows


def load_record():
    with open(RECORD, encoding='utf-8', newline='') as fh:
        return {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}


def load_texts():
    lines = TEXTS.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return {r['id']: r for r in (dict(zip(head, l.split('\t'))) for l in lines[1:] if l)}


REC = TXT = None


def fill(t, **extra):
    def sub(m):
        k = m.group(1)
        if k in extra:
            return str(extra[k])
        if k.endswith('_SUM2'):
            return usd2(REC[k[:-1]]['value'])
        return REC[k]['printed']
    return re.sub(r'\{(\w+)\}', sub, t)


CSS = """
@font-face{font-family:'Inter';font-weight:500;src:url(fonts/Inter-Medium.otf)}
@font-face{font-family:'Inter';font-weight:600;src:url(fonts/Inter-SemiBold.otf)}
@font-face{font-family:'Inter';font-weight:700;src:url(fonts/Inter-Bold.otf)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:3000px;height:3000px;overflow:hidden}
body{background:var(--ground);color:var(--ink);font-family:'Inter';font-weight:600;-webkit-font-smoothing:antialiased}
.card{position:absolute;left:70px;top:50px;width:2860px;height:2904px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:flex-start}
.kicker{font-size:52px;font-weight:700;letter-spacing:4px;text-transform:uppercase;color:var(--grey);line-height:1.15;text-align:right;width:520px;margin-top:34px}
.hero{font-size:440px;font-weight:700;letter-spacing:-22px;color:var(--red);line-height:.76;margin:0 0 10px 0;white-space:nowrap}
.claim{font-size:80px;font-weight:700;line-height:1.03;letter-spacing:-1.2px}
.claim .br{font-size:56px;font-weight:600;color:var(--grey);letter-spacing:0;white-space:nowrap}
.key{display:flex;flex-wrap:wrap;align-items:center;gap:8px 30px;font-size:44px;font-weight:600;line-height:1.15}
.key.top1{margin-top:18px;padding-top:16px;border-top:3px solid var(--rule)}
.bhead{display:flex;justify-content:space-between;align-items:flex-end}
.key .sw{display:inline-block;width:56px;height:44px;border-radius:8px;vertical-align:-6px;margin-right:14px}
.key .sw.on{background:var(--red)}
.key .sw.off{border:4px solid var(--line)}
.key .k2{color:var(--grey)}
.roster{margin-top:14px;flex:1;display:flex;flex-direction:column;gap:10px}
.block{display:flex;flex-direction:column;gap:10px}
.blab{font-size:52px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--grey);line-height:1}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:16px}
.tile{border-radius:18px;padding:12px 16px 16px;display:flex;flex-direction:column;min-width:0;position:relative;overflow:hidden}
.tile.on{background:var(--red);color:var(--on_red);height:var(--tile_h)}
.tile.off{border:4px solid var(--line);color:var(--grey);padding:8px 18px 12px;align-self:start}
.tile .bar{margin:-12px -16px 8px;padding:7px 16px 5px;background:var(--on_red);color:var(--red);font-size:44px;font-weight:700;letter-spacing:3px;text-transform:uppercase;line-height:1.1}
.tile .nm{font-size:86px;font-weight:700;line-height:.96;letter-spacing:-2px;hyphens:manual;overflow-wrap:normal}
.tile .gv{font-size:44px;font-weight:600;line-height:1.1;margin-top:4px;white-space:nowrap}
.tile.on .gv{color:var(--on_red)}
.tile .money{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin-top:8px}
.tile .amt{font-size:66px;font-weight:700;line-height:1;letter-spacing:-1px}
.tile .chip{font-size:44px;font-weight:600;line-height:1;border:3px solid var(--on_red);border-radius:30px;padding:3px 14px 3px;white-space:nowrap}
.tile .bdg{display:flex;gap:10px;margin-top:14px}
.tile .b{width:66px;height:62px;border-radius:10px;font-size:46px;font-weight:700;line-height:56px;text-align:center;border:3px solid currentColor}
.tile.on .b.f{background:var(--on_red);color:var(--red);border-color:var(--on_red)}
.tile.on .b.e{opacity:1;color:var(--on_red);border-style:dashed}
.foot{margin-top:18px;padding-top:18px;border-top:3px solid var(--rule);display:flex;flex-direction:column;gap:10px}
.sums{display:flex;align-items:flex-end;gap:36px}
.sumE{display:flex;align-items:flex-end;gap:24px}
.sumE .v{font-size:120px;font-weight:700;line-height:.9;letter-spacing:-3px}
.sumE .d{font-size:46px;font-weight:600;line-height:1.15;white-space:nowrap}
.sumPL{display:flex;flex-direction:column;gap:4px;font-size:44px;width:1000px;font-weight:600;line-height:1.15;padding-bottom:2px}
.small{font-size:44px;font-weight:500;line-height:1.2;color:var(--grey);letter-spacing:-.3px}
.small.fair{color:var(--ink);font-weight:600}
"""


class Fig:
    def __init__(self):
        self.rows = []

    def el(self, i, kind, text, source, tile=None, shown=None):
        assert all(r['element_id'] != i for r in self.rows), i
        row = dict(element_id=i, kind=kind, text=text, source=source)
        row.update(tile or {})
        self.rows.append(row)
        return f'<span data-el="{esc(i)}">{esc(shown if shown is not None else text)}</span>'


def tile_cols(r):
    d = dict(side=r['side'], seat=r['seat_on_clerk_page'], member=r['member'], party=r['party'], state=r['state'], title=r['title'], table_row=str(r['_line']))
    for k, c in CH:
        d[k] = r[k]
        d[f'{k}_usd'] = r[c]
    return d


def has(r, c):
    return float(r[c] or 0) > 0


def tile(F, r, badges):
    tid = f"{'maj' if r['side'] == 'majority' else 'min'}{int(r['seat_on_clerk_page']):02d}"
    tc = tile_cols(r)
    src = f"table line {r['_line']}"
    on = any(has(r, c) for _k, c in CH)
    given, _sp, sur = r['member'].rpartition(' ')
    bar = f'<div class="bar">{F.el(tid + ".tt", "title", r["title"], src + " title", tc)}</div>' if r['title'] else ''
    nm = F.el(tid + '.nm', 'name', sur, src + ' member (last word)', tc, shown=BREAK.get(sur, sur))
    gv = F.el(tid + '.gv', 'name', f"{given} · {r['state']}", src + ' member (before the last space), state', tc)
    body = ''
    if badges:
        b = ''
        for k, c in CH:
            b += f'<div class="b {"f" if has(r, c) else "e"}" data-badge="{k}">{F.el(f"{tid}.{k}", "badge", k, f"{src} {k} ({r[k]}); {c} {r[c]}", tc)}</div>'
        body = f'<div class="bdg">{b}</div>'
    elif on:
        if has(r, 'E_employees_usd'):
            body += f'<div class="amt">{F.el(tid + ".E$", "amount", usd(r["E_employees_usd"]), src + " E_employees_usd", tc)}</div>'
        chips = ''
        for k, c, lab in (('P', 'P_anthropac_usd', 'CHIP_PAC'), ('L', 'L_lobbyists_usd', 'CHIP_LOB')):
            if has(r, c):
                chips += f'<div class="chip">{F.el(f"{tid}.{k}$", "chip", TXT[lab]["text"] + " " + usd(r[c]), f"{src} {c}; label {lab}", tc)}</div>'
        body = f'<div class="money">{body}{chips}</div>'
    return (f'<div class="tile {"on" if on else "off"}" data-tile="{tid}" data-on="{"1" if on else "0"}" data-row="{r["_line"]}">'
            f'{bar}<div class="nm">{nm}</div><div class="gv">{gv}</div>{body}</div>')


def order(rows):
    """Titled member first, then the other members with money by the employees' amount from the largest down (ties in
    seat order), then the members with none in seat order."""
    on = lambda r: any(has(r, c) for _k, c in CH)
    seat = lambda r: int(r['seat_on_clerk_page'])
    titled = [r for r in rows if r['title']]
    red = sorted((r for r in rows if not r['title'] and on(r)), key=lambda r: (-float(r['E_employees_usd']), seat(r)))
    off = sorted((r for r in rows if not r['title'] and not on(r)), key=seat)
    return titled + red + off


def page(form, badges):
    F = Fig()
    t = [r for r in load_table() if r['in_study'] == 'yes']
    n_any, n_vote = REC['N_ANY']['printed'], REC['N_VOTING']['printed']
    claim = TXT['CLAIM']['text']
    hero_txt = f'{n_any} of the {n_vote}'
    assert claim.startswith(hero_txt + ' '), 'the claim does not open with the counted hero'
    cut = claim.rindex(' (') + 1                      # the space stays with the claim, so the line may break before the bracket
    kicker = F.el('kicker', 'kicker', REC['T_MAST']['value'], 'T_MAST')
    hero = F.el('hero', 'hero', hero_txt, 'CLAIM (its opening words) <- N_ANY; N_VOTING')
    rest = F.el('claim', 'claim', claim[len(hero_txt):cut], 'CLAIM (after the opening words, before the bracket)')
    br = F.el('claim_br', 'claim', claim[cut:], 'CLAIM (the bracket)')
    k = lambda i, src, text: f'<div class="k2">{F.el(i, "key", text, src)}</div>'
    key_fill = (f'<div><span class="sw on"></span>{F.el("key.solid", "key", TXT["K_SOLID"]["text"], "K_SOLID")}</div>'
                f'<div><span class="sw off"></span>{F.el("key.outline", "key", TXT["K_OUTLINE"]["text"], "K_OUTLINE")}</div>')
    if badges:
        key_top = k('key.E', 'Q_LEG_E', 'E: ' + REC['Q_LEG_E']['printed'] + '.')
        key_min = k('key.P', 'Q_LEG_P', 'P: ' + REC['Q_LEG_P']['printed'] + '.') + k('key.L', 'K_LOB', 'L: ' + TXT['K_LOB']['text'].split(': ', 1)[1])
    else:
        key_top = k('key.large', 'K_LARGE', TXT['K_LARGE']['text'])
        key_min = k('key.pac', 'K_PAC', TXT['K_PAC']['text']) + k('key.lob', 'K_LOB', TXT['K_LOB']['text'])
    blocks = ''
    for side, lab, kk in (('majority', 'BLOCK_MAJ', key_fill), ('minority', 'BLOCK_MIN', key_min)):
        rows = order([r for r in t if r['side'] == side])
        blocks += (f'<div class="block"><div class="bhead"><div class="blab">{F.el("block_" + side[:3], "label", fill(TXT[lab]["text"]), lab + " <- N_" + side[:3].upper())}</div>'
                   f'<div class="key">{kk}</div></div>'
                   f'<div class="grid" data-side="{side}">' + ''.join(tile(F, r, badges) for r in rows) + '</div></div>')
    sums = (f'<div class="sumE"><div class="v">{F.el("sum.E", "number", REC["E_SUM"]["printed"], "E_SUM")}</div>'
            f'<div class="d">{F.el("sum.E.d", "label", TXT["SUM_E_LABEL"]["text"], "SUM_E_LABEL (Q_TRI_E)")}<br>'
            f'{F.el("sum.E.to", "count", fill(TXT["SUM_TO"]["text"], n=REC["E_N"]["printed"]), "SUM_TO <- E_N; N_VOTING")}</div></div>'
            f'<div class="sumPL"><div>{F.el("sum.P", "number", fill(TXT["SUM_P"]["text"]), "SUM_P <- P_SUM; P_N")}</div>'
            f'<div>{F.el("sum.L", "number", fill(TXT["SUM_L"]["text"]), "SUM_L <- L_SUM; L_N")}</div></div>')
    foot = (f'<div class="foot"><div class="sums">{sums}</div>'
            f'<div class="small fair">{F.el("fair", "foot", REC["Q_FAIR"]["printed"], "Q_FAIR")}</div>'
            f'<div class="small">{F.el("roster", "foot", fill(TXT["ROSTER"]["text"]), "ROSTER <- N_VOTING")}</div>'
            f'<div class="small">{F.el("sources", "sources", fill(TXT["SOURCES"]["text"]), "SOURCES <- Q_REPO")}</div></div>')
    vars_ = ';'.join(f'--{k}:{v}' for k, v in dict(FORMS[form], **({'tile_h': '330px'} if badges else {})).items())
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head>'
           f'<body style="{vars_}" data-form="{form}"><div class="card">'
           f'<div class="top"><div class="hero">{hero}</div><div class="kicker">{kicker}</div></div><div class="claim">{rest}<span class="br">{br}</span></div>'
           f'<div class="key top1">{key_top}</div><div class="roster">{blocks}</div>{foot}</div></body></html>')
    return doc, F


MEASURE = r"""() => {
  const out = [];
  const W = 3000, H = 3000;
  for (const s of document.querySelectorAll('span[data-el]')) {
    const cs = getComputedStyle(s);
    const rs = [...s.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    const tile = s.closest('[data-tile]');
    let bg = 'none', el = s;
    while (el) { const b = getComputedStyle(el).backgroundColor; if (b && b !== 'rgba(0, 0, 0, 0)') { bg = b; break; } el = el.parentElement; }
    const lh = parseFloat(cs.lineHeight);       // each line's box: the line height, centred on the glyphs' content area
    for (const r of rs) out.push({kind: 'text', id: s.dataset.el, x: r.left, y: (lh < r.height ? r.top + (r.height - lh) / 2 : r.top), w: r.width, h: Math.min(lh, r.height),
      font_px: parseFloat(cs.fontSize), color: cs.color, bg: bg, tile: tile ? tile.dataset.tile : ''});
  }
  for (const t of document.querySelectorAll('[data-tile]')) {
    const r = t.getBoundingClientRect(), cs = getComputedStyle(t);
    out.push({kind: 'tile', id: t.dataset.tile, x: r.left, y: r.top, w: r.width, h: r.height, font_px: 0,
      color: cs.borderTopColor + ' ' + cs.borderTopStyle + ' ' + cs.borderTopWidth, bg: cs.backgroundColor, tile: t.dataset.on});
  }
  const card = document.querySelector('.card').getBoundingClientRect();
  out.push({kind: 'card', id: 'card', x: card.left, y: card.top, w: card.width, h: card.height, font_px: 0, color: '', bg: '', tile: ''});
  out.push({kind: 'page', id: 'page', x: 0, y: 0, w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight, font_px: 0, color: '', bg: '', tile: ''});
  return out;
}"""


def render(html_path, png_path, layout_path):
    from playwright.sync_api import sync_playwright
    doc = html_path.read_text(encoding='utf-8')
    for name, _w in FONT_FILES:
        data = base64.b64encode((FONTS / name).read_bytes()).decode('ascii')
        assert doc.count(f'url(fonts/{name})') == 1, name
        doc = doc.replace(f'url(fonts/{name})', f'url(data:font/otf;base64,{data})')
    home = tempfile.mkdtemp(prefix='chrome_home_')
    env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home, XDG_CACHE_HOME=home)
    args = ['--disable-crash-reporter', '--disable-crashpad-for-testing', '--crash-dumps-dir=' + home, '--font-render-hinting=none']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=ARGS.chrome, args=args, env=env) if ARGS.chrome else pw.chromium.launch(args=args, env=env)
        pg = b.new_page(viewport={'width': SIZE, 'height': SIZE}, device_scale_factor=1)
        pg.set_default_timeout(60000)
        pg.set_content(doc, wait_until='load')
        faces = [f'{w} 40px "Inter"' for _n, w in FONT_FILES]
        loaded = pg.evaluate('async (faces) => { for (const f of faces) await document.fonts.load(f); await document.fonts.ready; '
                             'return faces.filter(f => document.fonts.check(f)).length; }', faces)
        if loaded != len(faces):
            raise RuntimeError(f'fonts not loaded: {loaded} of {len(faces)}')
        boxes = pg.evaluate(MEASURE)
        pg.screenshot(path=str(png_path), clip={'x': 0, 'y': 0, 'width': SIZE, 'height': SIZE})
        version = b.version
        b.close()
    cols = ['kind', 'id', 'x', 'y', 'w', 'h', 'font_px', 'color', 'bg', 'tile']
    with open(layout_path, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for bx in boxes:
            w.writerow([round(bx[c], 2) if isinstance(bx[c], float) else bx[c] for c in cols])
    from PIL import Image
    return Image.open(png_path).size + (version,)


COLS = ['element_id', 'kind', 'text', 'source', 'side', 'seat', 'member', 'party', 'state', 'title', 'E', 'E_usd', 'P', 'P_usd', 'L', 'L_usd', 'table_row']
ARGS = None


def main():
    global ARGS, REC, TXT
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    ap.add_argument('--badges', action='store_true')
    ARGS = ap.parse_args()
    REC, TXT = load_record(), load_texts()
    out = pathlib.Path(ARGS.outdir)
    out.mkdir(parents=True, exist_ok=True)
    suf = '_badges' if ARGS.badges else ''
    for form, stem, el_name, lay in (('light', 'figure', 'elements', 'layout'), ('dark', 'figure_dark', 'elements_dark', 'layout_dark')):
        doc, F = page(form, ARGS.badges)
        hp = out / f'{stem}{suf}.html'
        with open(hp, 'x', encoding='utf-8') as fh:
            fh.write(doc)
        with open(out / f'{el_name}{suf}.tsv', 'x', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n')
            w.writerow(COLS)
            for r in F.rows:
                w.writerow([r.get(c, '') for c in COLS])
        size = ''
        if ARGS.render:
            png = out / f'{stem}{suf}.png'
            assert not png.exists(), png
            size = '; picture %dx%d; browser %s' % render(hp, png, out / f'{lay}{suf}.tsv')
        print(f'{stem}{suf}: elements {len(F.rows)}{size}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
