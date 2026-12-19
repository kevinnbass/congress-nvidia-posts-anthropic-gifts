#!/usr/bin/env python3
"""Draw card_7 (PNG, 3000 px wide, at most 1.25 times as tall) and its HTML from tables/overlap_7.tsv.
Run from the folder above build/:  python3 -I build/build_card_7.py [--root DIR]
Writes card_7.png, card_7.html, card_7.spec.json, elements.tsv (every text piece and mark as drawn, each with the
table, row and column it is read from) and views/card_7_{1200,430,390}.png under the root."""
import base64, csv, html, json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')

# ---- one table of colours and type
C = dict(paper='#faf9f5', ink='#141413', ink2='#4a4843', ink3='#77736a', line='#e1dcd0',
         acc='#c96442', acc_t='#9a3e20', D='#275a82', R='#b04130')
W, M = 3000, 135
AS_OF = 'Dec. 18, 2026'
ROW_PT, FOOT_PT = 74, 72
NBSP = ' '
OV = 'tables/overlap_7.tsv'
FIXED = 'build/build_card_7.py (fixed text)'


def inter(size, wght):
    f = ImageFont.truetype(os.path.join(FONTS, 'inter.woff2'), size)
    f.set_variation_by_axes([min(32, max(14, size / 3)), wght])
    return f


def news(size, wght):
    f = ImageFont.truetype(os.path.join(FONTS, 'newsreader.woff2'), size)
    f.set_variation_by_axes([wght, 72])
    return f


def wrap(text, font, width):
    """Wrap at plain spaces only, so a bill number ('H.R. 9442') never breaks."""
    text = re.sub(r'\b(H\.R\.|S\.) (\d)', lambda m: m.group(1) + NBSP + m.group(2), text)
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip(' ')
        if font.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def chip_lines(chip):
    """'Chip Security Act (S. 1705), cosponsor; 2 more bills' -> ['Chip Security Act', 'S. 1705, cosponsor', '+ 2 more bills']"""
    m = re.match(r'(.+?) \((.+?)\), (sponsor|cosponsor)(?:; (.+))?$', chip)
    if not m:
        raise SystemExit(f'chip cell not in the expected form: {chip}')
    out = [m.group(1), f'{m.group(2)}, {m.group(3)}']
    if m.group(4):
        out.append('+ ' + m.group(4))
    return out


def spec_from_tables():
    rows = list(csv.DictReader(open(os.path.join(ROOT, OV), encoding='utf-8'), delimiter='\t'))
    return dict(
        kicker='CHIP EXPORTS AND DATA CENTERS', kicker_right=AS_OF.upper(), number=str(len(rows)),
        headline_plain='members of Congress back a chip-export bill and are on record ',
        headline_accent='for pausing new data centers.',
        key=[('bill', 'On a pause bill'), ('own', 'For a pause in their own words')],
        legend=[('D', 'Democrat'), ('R', 'Republican')],
        col_heads=['CHIP-EXPORT BILL', 'DATA-CENTER PAUSE'],
        group_label='IN THEIR OWN WORDS',
        rows=[dict(member=r['member'], party=r['party'], party_state=r['party_state'], chamber=r['chamber'],
                   chip=r['chip_card'], kind='bill' if r['pause_kind'] == 'on a pause bill' else 'own', pause=r['pause_card'])
              for r in rows],
        foot=['Chip-export bills: the Chip Security, AI OVERWATCH, MATCH, Remote Access Security and GAIN AI Acts '
              '(as of Dec. 10). Pause bills read Dec. 18, 2026.'],
    )


def mark(dr, kind, x, y, s):
    if kind == 'bill':
        dr.ellipse([x, y, x + s, y + s], fill=C['ink'])
    else:
        dr.ellipse([x, y, x + s, y + s], outline=C['ink'], width=max(5, s // 8))


def draw(spec):
    def layout(dr, el):
        def text(eid, xy, s, font, size, col, table, row, column):
            if dr:
                dr.text(xy, s, font=font, fill=C[col])
                el.append(dict(id=eid, kind='text', text=s.replace(NBSP, ' '), x=round(xy[0]), y=round(xy[1]), size=size, colour=C[col],
                               table=table, row=row, column=column))

        def spaced(eid, x, y, s, font, size, col, table, row, column, gap):
            if dr:
                for ch in s:
                    dr.text((x, y), ch, font=font, fill=C[col])
                    x += font.getlength(ch) + gap
                el.append(dict(id=eid, kind='text', text=s, x=round(x), y=round(y), size=size, colour=C[col], table=table, row=row, column=column))

        k = inter(72, 600)
        spaced('kicker', M, 118, spec['kicker'], k, 72, 'ink3', FIXED, '-', 'kicker', 7)
        kr = spec['kicker_right']
        xr = W - M - sum(k.getlength(ch) + 7 for ch in kr) + 7
        spaced('kicker_date', xr, 118, kr, k, 72, 'ink3', 'congress_gov/responses.tsv', 'the pause-bill reads', 'read_utc (Central day)', 7)
        if dr: dr.rectangle([M, 250, W - M, 253], fill=C['line'])
        top = 300
        nf = news(430, 650)
        nb = nf.getbbox(spec['number'])
        if dr:
            dr.rectangle([M, top + 30, M + 22, top + 30 + (nb[3] - nb[1])], fill=C['acc'])
            el.append(dict(id='number_bar', kind='mark', text='', x=M, y=top + 30, size=22, colour=C['acc'], table=OV, row='-', column='count of rows'))
        text('number', (M + 70 - nb[0], top + 30 - nb[1]), spec['number'], nf, 430, 'ink', OV, '-', 'count of rows')
        nx = M + 70 + (nb[2] - nb[0]) + 90
        hf = news(118, 650)
        words = (spec['headline_plain'] + spec['headline_accent']).split()
        first_acc = len(words) - len(spec['headline_accent'].split())
        hy, wi = top + 20, 0
        for li, ln in enumerate(wrap(' '.join(words), hf, W - M - nx)):
            xx = nx
            for w in ln.split(' '):
                if dr: dr.text((xx, hy), w, font=hf, fill=C['acc_t'] if wi >= first_acc else C['ink'])
                xx += hf.getlength(w + ' ')
                wi += 1
            if dr:
                el.append(dict(id=f'headline_{li + 1}', kind='text', text=ln, x=nx, y=hy, size=118, colour=f"{C['ink']} / {C['acc_t']}",
                               table=FIXED, row='-', column='headline'))
            hy += int(118 * 1.08)
        y = max(top + 30 + (nb[3] - nb[1]), hy) + 56
        lf = inter(72, 500)
        for i in range(2):
            kind, label = spec['key'][i]
            p, plabel = spec['legend'][i]
            if dr:
                mark(dr, kind, M, y + 14, 50)
                el.append(dict(id=f'key_mark_{kind}', kind='mark', text=kind, x=M, y=y + 14, size=50, colour=C['ink'], table=FIXED, row='-', column='key'))
            text(f'key_{kind}', (M + 76, y), label, lf, 72, 'ink2', FIXED, '-', 'key')
            if dr:
                dr.rectangle([1720, y + 16, 1766, y + 62], fill=C[p])
                el.append(dict(id=f'legend_mark_{p}', kind='mark', text=p, x=1720, y=y + 16, size=46, colour=C[p], table=FIXED, row='-', column='legend'))
            text(f'legend_{p}', (1792, y), plabel, lf, 72, 'ink2', FIXED, '-', 'legend')
            y += 92
        y += 34
        cx = [M, 915, 1720]
        cw = [cx[1] - cx[0] - 40, cx[2] - cx[1] - 50, W - M - cx[2] - 76]
        hfh = inter(70, 650)
        for i, t in enumerate(spec['col_heads']):
            if sum(hfh.getlength(ch) + 5 for ch in t) - 5 > W - M - cx[i + 1]:
                raise SystemExit(f'column head wider than its column: {t}')
            spaced(f'col_head_{i + 1}', cx[i + 1] + (76 if i == 1 else 0), y, t, hfh, 70, 'acc_t', FIXED, '-', 'column head', 5)
        y += 105
        if dr: dr.rectangle([M, y, W - M, y + 5], fill=C['ink'])
        y += 5
        nmf, sub, body = inter(84, 700), inter(72, 450), inter(ROW_PT, 540)
        LH = round(ROW_PT * 1.16)
        gl = inter(64, 650)
        for i, r in enumerate(spec['rows']):
            line = i + 2
            y0 = y + 30
            if dr:
                dr.rectangle([M, y0 + 20, M + 42, y0 + 62], fill=C[r['party']])
                el.append(dict(id=f'row{i + 1}_party_mark', kind='mark', text=r['party'], x=M, y=y0 + 20, size=42, colour=C[r['party']],
                               table=OV, row=f'line {line}', column='party'))
            yy = y0
            for j, ln in enumerate(wrap(r['member'], nmf, cw[0] - 64)):
                text(f'row{i + 1}_name_{j + 1}', (M + 64, yy), ln, nmf, 84, 'ink', OV, f'line {line}', 'member')
                yy += 96
            text(f'row{i + 1}_party_state', (M + 64, yy + 2), f"{r['party_state']} · {r['chamber']}", sub, 72, 'ink2', OV, f'line {line}', 'party_state, chamber')
            yy += 2 + 84
            ye = y0 + 6
            for j, ln in enumerate(chip_lines(r['chip'])):
                if body.getlength(ln) > cw[1]:
                    raise SystemExit(f'chip line wider than its column: {ln}')
                text(f'row{i + 1}_chip_{j + 1}', (cx[1], ye), ln, body, ROW_PT, 'ink', OV, f'line {line}', 'chip_card')
                ye += LH
            if dr:
                mark(dr, r['kind'], cx[2], y0 + 24, 44)
                el.append(dict(id=f'row{i + 1}_pause_mark', kind='mark', text=r['kind'], x=cx[2], y=y0 + 24, size=44, colour=C['ink'],
                               table=OV, row=f'line {line}', column='pause_kind'))
            yp = y0 + 6
            for j, ln in enumerate(wrap(r['pause'], body, cw[2])):
                text(f'row{i + 1}_pause_{j + 1}', (cx[2] + 76, yp), ln, body, ROW_PT, 'ink', OV, f'line {line}', 'pause_card')
                yp += LH
            y = max(yy, ye, yp) + 26
            if i < len(spec['rows']) - 1:
                nxt = spec['rows'][i + 1]['kind']
                if nxt != r['kind']:
                    # the heavier rule between the bill rows and the own-words rows, with its label
                    y += 26
                    if dr:
                        dr.rectangle([M, y, W - M, y + 5], fill=C['ink2'])
                        lw = sum(gl.getlength(ch) + 5 for ch in spec['group_label']) - 5
                        dr.rectangle([cx[2] + 76 - 24, y - 40, cx[2] + 76 + lw + 24, y + 45], fill=C['paper'])
                    spaced('group_label', cx[2] + 76, y - 32, spec['group_label'], gl, 64, 'ink3', OV, '-', 'pause_kind', 5)
                    y += 26
                elif dr:
                    dr.rectangle([M, y, W - M, y + 3], fill=C['line'])
            y += 3
        if dr: dr.rectangle([M, y, W - M, y + 5], fill=C['ink'])
        y += 5 + 44
        ff = inter(FOOT_PT, 450)
        flines = wrap(spec['foot'][0], ff, W - 2 * M)
        if len(flines) > 2:
            raise SystemExit(f'the foot needs {len(flines)} lines: at most 2')
        for j, t in enumerate(flines):
            text(f'foot_{j + 1}', (M, y), t, ff, FOOT_PT, 'ink2', 'inputs/hk1/LIMITS.md points 1 and 11; congress_gov/responses.tsv', '-', 'foot')
            y += round(FOOT_PT * 1.33)
        return y + 56

    h = max(W, layout(None, None))
    if h > int(W * 1.25):
        raise SystemExit(f'card would be {h} px tall: over 1.25 times its width')
    img = Image.new('RGB', (W, h), C['paper'])
    el = []
    layout(ImageDraw.Draw(img), el)
    return img, h, el


def html_card(spec, h):
    def b64(fn):
        return base64.b64encode(open(os.path.join(FONTS, fn), 'rb').read()).decode()
    e = html.escape
    mk = {'bill': '&#9679;', 'own': '&#9675;'}
    trs = []
    for i, r in enumerate(spec['rows']):
        if i and r['kind'] != spec['rows'][i - 1]['kind']:
            trs.append(f'<tr class="grp"><td></td><td></td><td>{e(spec["group_label"])}</td></tr>')
        trs.append(f'<tr><td class="who"><span class="pm {r["party"]}"></span><b>{e(r["member"])}</b><br><span class="sub">{e(r["party_state"])} · {e(r["chamber"])}</span></td>'
                   f'<td>{"<br>".join(e(x) for x in chip_lines(r["chip"]))}</td><td><span class="km">{mk[r["kind"]]}</span> {e(r["pause"])}</td></tr>')
    key = ''.join(f'<div><span class="km">{mk[k]}</span> {e(l)}<span class="pl"><span class="pm {p}"></span>{e(pl)}</span></div>'
                  for (k, l), (p, pl) in zip(spec['key'], spec['legend']))
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{e(spec["number"])} {e(spec["headline_plain"] + spec["headline_accent"])}</title>
<style>
@font-face{{font-family:Inter;src:url(data:font/woff2;base64,{b64("inter.woff2")}) format("woff2");font-weight:100 900}}
@font-face{{font-family:Newsreader;src:url(data:font/woff2;base64,{b64("newsreader.woff2")}) format("woff2");font-weight:200 800}}
body{{margin:0;background:{C["paper"]};color:{C["ink"]};font-family:Inter,sans-serif}}
.card{{width:1000px;min-height:{round(h / 3)}px;margin:0 auto;padding:40px 45px;box-sizing:border-box}}
.kick{{display:flex;justify-content:space-between;font-weight:600;font-size:24px;letter-spacing:2.3px;color:{C["ink3"]};border-bottom:1px solid {C["line"]};padding-bottom:18px}}
.head{{display:flex;gap:30px;align-items:flex-start;margin-top:24px}}
.num{{font-family:Newsreader,serif;font-weight:650;font-size:143px;line-height:.8;border-left:7px solid {C["acc"]};padding-left:16px}}
.hl{{font-family:Newsreader,serif;font-weight:650;font-size:39px;line-height:1.08;margin:6px 0 0}}
.hl em{{font-style:normal;color:{C["acc_t"]}}}
.key{{margin:24px 0 10px;font-size:24px;color:{C["ink2"]}}} .key div{{position:relative;margin:4px 0}} .pl{{position:absolute;left:530px}}
.pm{{display:inline-block;width:15px;height:15px;margin-right:8px}} .D{{background:{C["D"]}}} .R{{background:{C["R"]}}}
.km{{font-size:22px}}
table{{width:100%;border-collapse:collapse;font-size:25px;font-weight:540}}
th{{text-align:left;font-size:23px;letter-spacing:1.7px;color:{C["acc_t"]};font-weight:650;padding:10px 0;border-bottom:2px solid {C["ink"]}}}
td{{vertical-align:top;padding:12px 16px 12px 0;border-bottom:1px solid {C["line"]}}}
tr.grp td{{border-bottom:2px solid {C["ink2"]};font-size:21px;letter-spacing:1.6px;color:{C["ink3"]};font-weight:650;padding:6px 0}}
tr:last-child td{{border-bottom:2px solid {C["ink"]}}}
td.who b{{font-size:28px}} .sub{{font-size:24px;font-weight:450;color:{C["ink2"]};margin-left:23px}}
.foot{{margin-top:16px;font-size:24px;color:{C["ink2"]}}} .foot p{{margin:0}}
</style></head><body><div class="card">
<div class="kick"><span>{e(spec["kicker"])}</span><span>{e(spec["kicker_right"])}</span></div>
<div class="head"><div class="num">{e(spec["number"])}</div><p class="hl">{e(spec["headline_plain"])}<em>{e(spec["headline_accent"])}</em></p></div>
<div class="key">{key}</div>
<table><tr><th style="width:28.5%"></th><th style="width:25%">{e(spec["col_heads"][0])}</th><th>{e(spec["col_heads"][1])}</th></tr>
{chr(10).join(trs)}
</table>
<div class="foot">{"".join(f"<p>{e(t)}</p>" for t in spec["foot"])}</div>
</div></body></html>
'''


def main():
    spec = spec_from_tables()
    img, h, el = draw(spec)
    img.save(os.path.join(ROOT, 'card_7.png'), optimize=True)
    spec['size'] = [W, h]
    json.dump(spec, open(os.path.join(ROOT, 'card_7.spec.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    open(os.path.join(ROOT, 'card_7.html'), 'w', encoding='utf-8').write(html_card(spec, h))
    cols = ['id', 'kind', 'text', 'x', 'y', 'size', 'colour', 'table', 'row', 'column']
    with open(os.path.join(ROOT, 'elements.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for x in el:
            w.writerow([x[c] for c in cols])
    os.makedirs(os.path.join(ROOT, 'views'), exist_ok=True)
    for vw in (1200, 430, 390):
        img.resize((vw, round(h * vw / W)), Image.LANCZOS).save(os.path.join(ROOT, 'views', f'card_7_{vw}.png'), optimize=True)
    print(f'card_7 {W}x{h}; {len(el)} elements')


if __name__ == '__main__':
    main()
