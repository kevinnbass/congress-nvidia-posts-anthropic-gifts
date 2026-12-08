#!/usr/bin/env python3
"""Writes the page figure.png is rendered from (figure.html) and the table of every text drawn on it (elements.tsv), from
record.tsv, record/fixed_words.tsv (the second title line's wording, to place its four figures), build/card_style.css and the
three font files of build/fonts/ (embedded in the page). With --render it also renders the page with a Chromium browser through
Playwright, 1500 by 1500 css px at scale 2, to figure.png (3000 by 3000 px): build/layout.js sets each bar's length and each
dashed line from the shares on one scale, places the labels, and lists any text that overlaps or runs outside; the script stops
if one does, or if a drawn text differs from its element.

Usage: python3 -I -B build/build.py --record FILE --outdir DIR [--render [--chrome PATH]]      (refuses output files that exist)
--chrome names the browser program (default: the Chromium that Playwright installs).
Prints one line: the element count and, when rendered, the picture's size, the browser's version and the layout's verdict."""
import argparse
import base64
import csv
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
esc = html.escape
ORDER = [('all', 'all', None), ('senate', 'chamber', None), ('banking', 'committee', 'senate'), ('house', 'chamber', None),
         ('intel', 'committee', 'house'), ('hfa', 'committee', 'house'), ('ccp', 'committee', 'house')]


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def page(R, fixed):
    """The page as one string, and the elements: (id, kind, text, record ids)."""
    elements = []

    def el(eid, kind, rid):
        elements.append([eid, kind, R[rid]['printed'], rid])
        return f'data-el="{eid}"'

    faces = []
    for weight, name in ((400, 'Regular'), (700, 'Bold'), (800, 'ExtraBold')):
        data = base64.b64encode((HERE / 'fonts' / f'Inter-{name}.otf').read_bytes()).decode('ascii')
        faces.append(f'@font-face{{font-family:"Chart Inter";font-weight:{weight};src:url(data:font/otf;base64,{data}) '
                     f'format("opentype");font-display:block}}')
    css = (HERE / 'card_style.css').read_text(encoding='utf-8')

    parts = []
    # the second title line: its fixed wording split at the four figures
    pieces = re.split(r'(\{KPCT_\w+\})', fixed['W_KICKER']['text'])
    kick_attr = el('kicker', 'title, second line', 'T_KICKER')
    kick = []
    for p in pieces:
        m = re.fullmatch(r'\{KPCT_(\w+)\}', p)
        if m:
            key = m.group(1)
            kick.append(f'<span {el("kicker_fig_" + key, "number in title second line", "KPCT_" + key)}>{esc(R["KPCT_" + key]["printed"])}</span>')
        else:
            kick.append(esc(p))
    parts.append(f'<h1><span {el("title", "title", "T_TITLE")}>{esc(R["T_TITLE"]["printed"])}</span>'
                 f'<em {kick_attr}>{"".join(kick)}</em></h1>')
    parts.append(f'<div class="legend"><span><i class="sw dark"></i><i class="dash"></i><span {el("legend_1", "legend", "T_LEGEND_1")}>{esc(R["T_LEGEND_1"]["printed"])}</span></span>'
                 f'<span><i class="sw red"></i><span {el("legend_2", "legend", "T_LEGEND_2")}>{esc(R["T_LEGEND_2"]["printed"])}</span></span></div>')
    parts.append(f'<div class="cols"><div></div><div {el("col_share", "column head", "T_COL_SHARE")}>{esc(R["T_COL_SHARE"]["printed"])}</div>'
                 f'<div class="r" {el("col_k10", "column head", "T_COL_K10")}>{esc(R["T_COL_K10"]["printed"])}</div>'
                 f'<div class="r" {el("col_dollars", "column head", "T_COL_DOLLARS")}>{esc(R["T_COL_DOLLARS"]["printed"])}</div></div>')
    chart = []
    for key, kind, chamber in ORDER:
        if key == 'senate':
            chart.append(f'<div class="ghead" {el("ghead_senate", "group head", "T_GHEAD_SENATE")}>{esc(R["T_GHEAD_SENATE"]["printed"])}</div>')
        if key == 'house':
            chart.append(f'<div class="ghead" {el("ghead_house", "group head", "T_GHEAD_HOUSE")}>{esc(R["T_GHEAD_HOUSE"]["printed"])}</div>')
        name_id = f'T_NAME_{key}' if kind != 'committee' else f'NAME_{key}'
        ref = R[f'FRAC_{chamber}']['value'] if kind == 'committee' else ''
        color = 'red' if kind == 'committee' else 'dark'
        note_html = ''
        if kind == 'committee':
            note_html = f'<i {el("note_" + key, "comparison note", "T_NOTE_" + key)}>{esc(R["T_NOTE_" + key]["printed"])}</i>'
        chart.append(
            f'<div class="row {kind}{" all" if key == "all" else ""}" data-key="{key}" data-share="{R["FRAC_" + key]["value"]}" data-ref="{ref}" data-chamber="{chamber or ""}">'
            f'<div class="name" {el("name_" + key, "row name", name_id)}>{esc(R[name_id]["printed"])}</div>'
            f'<div class="plot"><div class="bar {color}" data-bar="{key}"></div>'
            f'<div class="lab"><b {el("label_" + key, "bar label", "T_LABEL_" + key)}>{esc(R["T_LABEL_" + key]["printed"])}</b>{note_html}</div></div>'
            f'<div class="v" {el("k10_" + key, "column value", "K10_" + key)}>{esc(R["K10_" + key]["printed"])}</div>'
            f'<div class="v" {el("dollars_" + key, "column value", "USD_" + key)}>{esc(R["USD_" + key]["printed"])}</div>'
            f'</div>')
    chart.append('<div class="ref" data-ref-for="senate"></div><div class="ref" data-ref-for="house"></div>')
    parts.append('<div class="chart">' + ''.join(chart) + '</div>')
    parts.append(
        f'<footer><div class="why" {el("foot_why", "foot", "T_FOOT_WHY")}>{esc(R["T_FOOT_WHY"]["printed"])}</div>'
        f'<div {el("foot_count", "foot", "T_FOOT_COUNT")}>{esc(R["T_FOOT_COUNT"]["printed"])}</div>'
        f'<div {el("foot_overlap", "foot", "T_FOOT_OVERLAP")}>{esc(R["T_FOOT_OVERLAP"]["printed"])}</div>'
        f'<div {el("foot_source", "foot", "T_FOOT_SOURCE")}>{esc(R["T_FOOT_SOURCE"]["printed"])}</div></footer>')
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{"".join(faces)}{css}</style></head>'
           f'<body><div class="wrap">{"".join(parts)}</div></body></html>')
    return doc, elements


def render(doc, chrome, png_path):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    layout_js = (HERE / 'layout.js').read_text(encoding='utf-8')
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--disable-crash-reporter']) if chrome else pw.chromium.launch(args=['--disable-crash-reporter'])
        version = b.version
        ctx = b.new_context(viewport={'width': 1500, 'height': 1500}, device_scale_factor=2, offline=True)
        pg = ctx.new_page()
        pg.route('**/*', lambda route: route.abort() if not route.request.url.startswith('data:') else route.continue_())
        pg.set_content(doc)
        ok = pg.evaluate("""async () => { const ws=[400,700,800];
          await Promise.all(ws.map(w=>document.fonts.load(w+' 24px "Chart Inter"'))); await document.fonts.ready;
          return getComputedStyle(document.body).fontFamily === '"Chart Inter"' && ws.every(w=>document.fonts.check(w+' 24px "Chart Inter"')); }""")
        if not ok:
            sys.exit('the embedded fonts were not loaded')
        geo = pg.evaluate(layout_js)
        texts = pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('[data-el]')].map(e => [e.dataset.el, e.textContent]))")
        png = pg.screenshot(animations='disabled')
        b.close()
    if geo['bad']:
        sys.exit('layout: ' + '; '.join(geo['bad']))
    with open(png_path, 'xb') as fh:
        fh.write(png)
    with Image.open(png_path) as im:
        size = im.size
    return texts, size, version


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--record', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default=None)
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for f in ('figure.html', 'elements.tsv') + (('figure.png',) if a.render else ()):
        if (out / f).exists():
            sys.exit(f'{out / f} exists; give a new folder')
    R = {r['id']: r for r in read_tsv(a.record)}
    lines = (FOLDER / 'record' / 'fixed_words.tsv').read_text(encoding='utf-8').split('\n')   # plain tab-separated text
    fixed = {r['id']: r for r in (dict(zip(lines[0].split('\t'), l.split('\t'))) for l in lines[1:] if l)}
    doc, elements = page(R, fixed)
    with open(out / 'figure.html', 'x', encoding='utf-8') as fh:
        fh.write(doc)
    with open(out / 'elements.tsv', 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['element', 'kind', 'text', 'record_id'])
        w.writerows(elements)
    line = f'figure.html and elements.tsv: {len(elements)} elements'
    if a.render:
        texts, size, version = render(doc, a.chrome, out / 'figure.png')
        diff = [e[0] for e in elements if texts.get(e[0]) != e[2]]
        if diff or len(texts) != len(elements):
            sys.exit(f'drawn texts differ from elements.tsv: {diff}')
        line += (f'; render ok: picture {size[0]}x{size[1]}; browser {version}; every drawn text equals its element; '
                 f'none overlapping, none outside')
    print(line)


if __name__ == '__main__':
    main()
