"""Draws the card from record.tsv and record/card.tsv: writes figure.html (the page the picture is rendered from) and
elements.tsv (every text drawn, with the record ids it rests on); with --render it renders figure.png from that page with a
Chrome or Chromium browser through Playwright for Python.

Usage: python3 -I -B build/build.py --record <dir>/record.tsv --outdir <dir> [--render [--chrome <path to the browser>]]
Writes only new files in --outdir (it refuses a file that exists) and removes nothing.
"""
import argparse
import csv
import os
import re
import struct
import sys
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
FONTS = HERE / 'fonts'
MARK = re.compile(r'\[\[([A-Za-z0-9_.]+)\]\]')
SLOT_ORDER = ('head_black', 'head_red', 'heads.0', 'heads.1', 'heads.2', 'block.mon', 'block.yr', 'block.what', 'block.rel',
              'block.rel2')
ROW_FIELDS = ('title', 'gray', 'by', 'said', 'num', 'unit', 'sub')

INK, MUTED, RULE, RED, TINT, PAPER, SOFT = "#1b211e", "#5a625e", "#d8d2c4", "#c8321f", "#f8e1d8", "#f7f4ee", "#f3b6a6"


def row_html(r):
    gray = f'<div class="gray" data-copy>{escape(r.get("gray", ""))}</div>' if r.get('gray') else ''
    said = f'<div class="said" data-copy><span class="by">{escape(r.get("by", "POSTED"))}</span> <b>"{escape(r["said"])}"</b></div>' if r.get('said') else ''
    cls = 'num ' + r.get('size', 'mid') + (' ghost' if r.get('ghost') else '')
    return f"""<section class="row{' ghostrow' if r.get('ghost') else ''}">
      <div class="what"><div class="title" data-copy>{escape(r['title'])}</div>{gray}{said}</div>
      <div class="res"><div class="{cls}" data-copy>{escape(r['num'])}</div>
        <div class="unit" data-copy>{escape(r.get('unit', ''))}</div><div class="sub" data-copy>{escape(r.get('sub', ''))}</div></div>
    </section>"""



STYLE = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Chart Inter";font-variant-numeric:tabular-nums}}
.wrap{{width:1500px;height:1500px;padding:40px 56px 22px;display:flex;flex-direction:column}}
h1{{font-size:46px;line-height:1.1;font-weight:800;letter-spacing:-1.4px}}
h1 em{{font-style:normal;color:{RED};display:block;margin-top:8px}}
.head{{display:grid;grid-template-columns:300px 30px minmax(0,1fr) 470px;margin-top:22px;font-size:20px;font-weight:800;letter-spacing:2.2px;align-items:end}}
.head div{{padding-bottom:10px;border-bottom:5px solid {INK}}}
.head .gap{{border-bottom:none}}
.head .r{{text-align:right;color:#fff;background:{RED};border-bottom-color:{RED};padding:10px 22px 10px 0}}
.body{{flex:1;display:grid;grid-template-columns:300px 30px minmax(0,1fr);min-height:0}}
.block{{background:{INK};color:#fff;border-radius:6px;margin:12px 0;padding:30px 26px;display:flex;flex-direction:column;justify-content:center}}
.mon{{font-size:34px;font-weight:800;letter-spacing:2px;color:{SOFT}}}
.yr{{font-size:96px;font-weight:800;letter-spacing:-3px;line-height:1}}
.bwhat{{font-size:32px;font-weight:700;line-height:1.16;margin-top:18px}}
.brel{{font-size:23px;font-weight:700;line-height:1.3;margin-top:26px;padding-top:18px;border-top:2px solid #59615d;color:{SOFT}}}
.brel b{{display:block;color:#fff;font-size:30px;font-weight:800;letter-spacing:-.5px}}
.rows{{display:flex;flex-direction:column;position:relative}}
.rows::before{{content:"";position:absolute;right:0;top:0;bottom:0;width:470px;background:{TINT}}}
.row{{flex:1 1 auto;display:grid;grid-template-columns:minmax(0,1fr) 470px;align-items:center;border-bottom:2px solid {RULE};position:relative;padding:8px 0}}
.row.ghostrow{{border-bottom:none}}
.what{{padding-left:6px;padding-right:14px}}
.title{{font-size:38px;font-weight:800;letter-spacing:-1px;line-height:1.08}}
.gray{{font-size:22px;color:{MUTED};margin-top:7px;line-height:1.25}}
.said{{font-size:23px;line-height:1.25;margin-top:8px}}
.said b{{font-weight:800}}
.by{{font-size:16px;font-weight:800;letter-spacing:1.5px;color:{MUTED};margin-right:4px}}
.res{{text-align:right;padding-right:22px}}
.num{{font-weight:800;line-height:.96;color:{RED};white-space:nowrap}}
.num.big{{font-size:104px;letter-spacing:-3.5px}}
.num.mid{{font-size:66px;letter-spacing:-2px}}
.num.ghost{{color:transparent;-webkit-text-stroke:3px {RED};letter-spacing:-1px}}
.unit{{font-size:23px;font-weight:800;margin-top:6px}}
.sub{{font-size:20px;color:{MUTED};margin-top:1px}}
footer{{padding-top:10px;font-size:19px;line-height:1.34;color:{MUTED}}}
footer div:first-child{{color:{INK};font-weight:700}}
"""

LAYOUT = """() => {
  const bad = [];
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) bad.push('page overflows');
  for (const e of document.querySelectorAll('[data-copy], .title, .num, .unit, .sub, .block, .row')) {
    if (e.scrollWidth > e.clientWidth + 1) bad.push('overflow across: ' + e.className + ' ' + e.textContent.slice(0, 40));
  }
  for (const e of document.querySelectorAll('.block, .row, .rows, .body')) {
    if (e.scrollHeight > e.clientHeight + 1) bad.push('overflow down: ' + e.className + ' ' + e.textContent.slice(0, 40));
  }
  for (const e of document.querySelectorAll('[data-copy], .title, .num, .unit, .sub')) {
    const r = e.getBoundingClientRect();
    if (r.right > 1500 || r.bottom > 1500 || r.left < 0 || r.top < 0) bad.push('outside page: ' + e.textContent.slice(0, 40));
  }
  for (const row of document.querySelectorAll('.row')) {
    const w = row.querySelector('.what').getBoundingClientRect(), n = row.querySelector('.res').getBoundingClientRect();
    if (w.right > n.left + 1) bad.push('text runs into the number column: ' + row.textContent.slice(0, 40));
  }
  return bad;
}"""


def html_doc(spec, extra=''):
    font_root = FONTS
    rules = []
    for weight, name in ((400, 'Regular'), (700, 'Bold'), (800, 'ExtraBold')):
        data = b64encode((font_root / f'Inter-{name}.otf').read_bytes()).decode('ascii')
        rules.append(f'@font-face{{font-family:"Chart Inter";font-weight:{weight};src:url(data:font/otf;base64,{data}) format("opentype");font-display:block}}')
    b = spec['block']
    h = spec['heads']
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{''.join(rules)}{STYLE}{extra}</style></head>
<body><div class="wrap">
<h1 data-copy>{escape(spec['head_black'])}<em>{escape(spec['head_red'])}</em></h1>
<div class="head"><div>{escape(h[0])}</div><div class="gap"></div><div>{escape(h[1])}</div><div class="r">{escape(h[2])}</div></div>
<div class="body">
  <div class="block"><div class="mon" data-copy>{escape(b['mon'])}</div><div class="yr" data-copy>{escape(b['yr'])}</div>
    <div class="bwhat" data-copy>{escape(b['what'])}</div><div class="brel" data-copy>{escape(b['rel'])}<br><b>{escape(b['rel2'])}</b></div></div>
  <div></div>
  <div class="rows">{''.join(row_html(r) for r in spec['rows'])}</div>
</div>
<footer><div data-copy>{escape(spec['foot'][0])}</div><div data-copy>{escape(spec['foot'][1])}</div></footer>
</div></body></html>"""




def read_plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def read_csv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_new(path, data):
    with open(path, 'x', encoding='utf-8', newline='') as f:
        f.write(data)


def write_tsv(path, header, rows):
    import io
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    write_new(path, buf.getvalue())


def fill(template, printed):
    ids = MARK.findall(template)
    for i in ids:
        if i not in printed:
            raise SystemExit(f'build: template names {i}, which is not a row of record.tsv')
    return MARK.sub(lambda m: printed[m.group(1)], template), ids


def make_spec(record_rows, card_rows):
    printed = {r['id']: r['printed'] for r in record_rows}
    spec = {'heads': [None, None, None], 'block': {}, 'rows': [], 'foot': [None, None]}
    elements = []
    rows = {}
    for c in card_rows:
        slot, kind, tpl = c['slot'], c['kind'], c['template']
        if kind == 'style':
            text, ids = tpl, []
        else:
            text, ids = fill(tpl, printed)
        if slot == 'css':
            spec['css'] = text
            continue
        if slot.startswith('row'):
            n, field = slot[3:].split('.', 1)
            r = rows.setdefault(int(n), {})
            if field == 'ghost':
                r['ghost'] = text == 'yes'
            else:
                r[field] = text
        elif slot.startswith('heads.'):
            spec['heads'][int(slot.split('.')[1])] = text
        elif slot.startswith('block.'):
            spec['block'][slot.split('.', 1)[1]] = text
        elif slot.startswith('foot.'):
            spec['foot'][int(slot.split('.')[1])] = text
        else:
            spec[slot] = text
        also = '; '.join(x.strip() for x in c['also_rests_on'].split(';') if x.strip())
        if kind != 'style':
            elements.append((c['element_id'], slot, kind, text, '; '.join(ids), also))
    spec['rows'] = [rows[k] for k in sorted(rows)]
    return spec, elements


def drawn_order(spec, elements):
    """The elements in the order the page prints them, each with its text as drawn (a quotation in its marks)."""
    by_slot = {e[1]: e for e in elements}
    out = []
    def add(slot, text=None):
        e = by_slot.get(slot)
        if e is None or e[3] == '':
            return
        out.append((e[0], e[2], e[3] if text is None else text, e[4], e[5]))
    for s in SLOT_ORDER:
        add(s)
    for n, r in enumerate(spec['rows'], 1):
        for fld in ROW_FIELDS:
            slot = f'row{n}.{fld}'
            if fld == 'by' and r.get('said') and slot not in by_slot:
                raise SystemExit('build: a quotation row needs its own by line in record/card.tsv')
            if fld == 'said' and r.get('said'):
                add(slot, '"' + r['said'] + '"')
            elif fld in ('by', 'gray') and not r.get('said') and fld == 'by':
                continue
            else:
                add(slot)
    add('foot.0')
    add('foot.1')
    return out


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data[16:24])


def render(doc, outdir, chrome):
    from playwright.sync_api import sync_playwright
    home = outdir / 'browser_home'
    home.mkdir()
    with sync_playwright() as p:
        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))
        kw = {'args': ['--headless=new', '--disable-crash-reporter'], 'env': env}
        if chrome:
            kw['executable_path'] = chrome
        browser = p.chromium.launch(**kw)
        version = browser.version
        page = browser.new_page(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        page.set_content(doc)
        ok = page.evaluate("""async () => { const ws=[400,700,800];
          await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Chart Inter"'))); await document.fonts.ready;
          return getComputedStyle(document.body).fontFamily === '"Chart Inter"' && ws.every(w=>document.fonts.check(w+' 24px "Chart Inter"')); }""")
        if not ok:
            raise SystemExit('build: the fonts of build/fonts/ were not applied')
        errors = page.evaluate(LAYOUT)
        if errors:
            raise SystemExit('build: layout test failed: ' + '; '.join(errors))
        png = page.screenshot(animations='disabled')
        browser.close()
    w, h = png_size(png)
    if (w, h) != (3000, 3000):
        raise SystemExit(f'build: picture is {w}x{h}, not 3000x3000')
    with open(outdir / 'figure.png', 'xb') as f:
        f.write(png)
    return version, w, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--record', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    a = ap.parse_args()
    outdir = Path(a.outdir)
    record_rows = read_csv(a.record)
    card_rows = read_plain(FOLDER / 'record' / 'card.tsv')
    spec, elements = make_spec(record_rows, card_rows)
    doc = html_doc(spec, spec.get('css', ''))
    write_new(outdir / 'figure.html', doc)
    drawn = drawn_order(spec, elements)
    write_tsv(outdir / 'elements.tsv', ['element_id', 'kind', 'text', 'rests_on', 'also_rests_on'], drawn)
    line = f'build: figure.html written; elements {len(drawn)}'
    if a.render:
        version, w, h = render(doc, outdir, a.chrome)
        line += f'; picture {w}x{h}; browser {version}; layout test: none overflowing, none outside'
    print(line)


if __name__ == '__main__':
    main()
