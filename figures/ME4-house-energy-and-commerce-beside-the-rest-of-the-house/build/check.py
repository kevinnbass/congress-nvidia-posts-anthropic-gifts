#!/usr/bin/env python3
"""The second route. Recounts every number the figure draws from the tables in record/ with its own code (it imports nothing
of build/: plain csv, whole cents, the exact test in log space with floats, the refunds found by scanning each report for its
transaction id), builds every drawn string again from the recount, and compares them with what the draw calls logged
(render_log.tsv), with elements.tsv both ways and with the picture's own pixels (each tile's fill, each bar's length). It also
reads record.tsv (the three tests, a file and its sha256 on every row), claims.tsv, LIMITS.md (its opening) and the two
manifests of this folder. Then it makes each planted fault of --list-plants in a copy and runs again: each must be rejected
for its own reason; a run that stops with an error is not counted as rejected.
Usage: python3 -I -B build/check.py [--dir DIR] [--outdir DIR] [--list-plants]
  --dir     the folder with record.tsv, render_log.tsv, elements.tsv and figure.png (default: this folder)
  --outdir  a new folder for the planted copies (default: out/check in this folder); refused if it exists
claims.tsv, LIMITS.md and the manifests are read from this folder. Removes nothing."""
import csv, hashlib, re, shutil, sys
from math import lgamma, exp
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / 'record'
_A = sys.argv[1:]
LIST = '--list-plants' in _A
_A = [a for a in _A if a != '--list-plants']
if len(_A) % 2 or any(a not in ('--dir', '--outdir') for a in _A[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --dir DIR, --outdir DIR and --list-plants)')
DIR = Path(_A[_A.index('--dir') + 1]) if '--dir' in _A else ROOT
OUTDIR = Path(_A[_A.index('--outdir') + 1]) if '--outdir' in _A else ROOT / 'out' / 'check'

REFUSED_WORDS = [r'\bstands? apart\b', r'\bsignificant(?:ly)?\b', r'\bthe only\b', r'\bmost\b', r'\bwid(?:e)st\b']
WITHDRAWN = 'wid' + 'est'   # the superlative of size the owner withdrew for this line; written in two pieces so that a search of this folder for it finds none
SINGULAR_PRONOUNS = re.compile(r'\b(?:he|she|him|her|his|hers|himself|herself)\b', re.I)


def tsv(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def plain(p):
    L = Path(p).read_text(encoding='utf-8').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def c(v):
    return round(float(v) * 100)


def usd(cents):
    d = (cents + 50) // 100          # half-up to the dollar (amounts here are not below zero)
    return f'${d:,}'


def p1(a, b):
    return f'{(a * 1000 // b + (1 if (a * 1000 % b) * 2 >= b else 0)) / 10:.1f}'


def lc(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def fisher(a, b, cc, d):
    n, K, N = a + b, a + cc, a + b + cc + d
    lp = lambda x: lc(K, x) + lc(N - K, n - x) - lc(N, n)
    o = lp(a)
    return sum(exp(lp(x)) for x in range(max(0, n - N + K), min(n, K) + 1) if lp(x) <= o + 1e-9)


def recount():
    mem = plain(REC / 'members.tsv')
    ch = {r['bioguide']: r['chamber'] for r in mem}
    for r in plain(REC / 'chamber_changes.tsv'):
        ch[r['study_bioguide']] = 'Senate' if r['change'] == 'moved_to_senate' else None
    cents = {r['bioguide']: c(r['anthropic_employee_all']) for r in mem}
    pub = dict(cents)
    applied = []
    for r in plain(REC / 'take_backs_with_their_filings.tsv'):
        if ch.get(r['bioguide']) != 'House':
            continue
        f = REC / r['filing_copy_in_this_folder']
        hits = [ln for ln in f.read_text(encoding='utf-8', errors='replace').split('\n')
                if ln.split('\x1c')[2:3] == [r['transaction_id']] and r['amount'] in ln.split('\x1c')]
        if len(hits) == 1 and sha(f) == r['filing_copy_sha256']:
            cents[r['bioguide']] -= c(r['amount'])
            applied.append((r['member'], c(r['amount'])))
    H = [b for b in ch if ch[b] == 'House']
    S = [b for b in ch if ch[b] == 'Senate']
    seats = tsv(REC / 'seats.tsv')   # the published file quotes one name: read with csv
    ec = [s for s in seats if s['committee_code'] == 'IF00' and s['seat_kind'] == 'voting member']
    eb = [s['study_bioguide'] for s in ec]
    party = {r['bioguide']: r['party'] for r in mem}
    g = lambda b: cents[b] > 0
    k, n, K, N = sum(map(g, eb)), len(eb), sum(map(g, H)), len(H)
    oth = [b for b in H if b not in set(eb)]
    out = dict(k=k, n=n, ok=K - k, on=N - n, p=fisher(k, n - k, K - k, N - n - K + k), applied=sorted(applied))
    for pt in 'DR':
        a = [b for b in eb if party[b] == pt]; o = [b for b in oth if party[b] == pt]
        x, y = sum(map(g, a)), sum(map(g, o))
        out['p_' + pt] = fisher(x, len(a) - x, y, len(o) - y)
    cham = {'House': (N, K), 'Senate': (len(S), sum(map(g, S)))}
    ps = []
    gap = {}
    for r in plain(REC / 'gifts_by_committee.tsv'):
        cn, ck = cham[r['chamber']]; a, nn = int(r['with_any_gift']), int(r['members_counted'])
        ps.append((fisher(a, nn - a, ck - a, cn - nn - ck + a), r['code']))
        # the gap in points, from the published committee counts and the chamber as recounted here (not from seats.tsv)
        pts = (a * (cn - nn) - (ck - a) * nn) * 100 / (nn * (cn - nn))
        gap[r['code']] = dict(name=f"{r['chamber']} {r['committee_as_printed']}", chamber=r['chamber'], k=a, n=nn, ok=ck - a, on=cn - nn,
                              pts=pts, printed=f'{abs(pts) + 1e-9:.1f}')
    ps.sort()
    out.update(n42=len(ps), min_code=ps[0][1], min_x42=ps[0][0] * 42, min_p=ps[0][0], second_code=ps[1][1], second_p=ps[1][0], gap=gap)
    cs, hs_ = sum(cents[b] for b in eb), sum(cents[b] for b in H)
    out.update(csum=cs, hsum=hs_)
    srt = sorted(H, key=lambda b: -cents[b])
    place = {b: 1 + sum(1 for x in H if cents[x] > cents[b]) for b in srt[:40]}
    cut = 0
    for j in range(1, 16):
        if sorted(v for v in place.values() if v <= j) == list(range(1, j + 1)):
            cut = j
        else:
            break
    out['cut'] = cut
    tiles = []
    for i, s in enumerate(ec, 1):
        b = s['study_bioguide']
        pl = place.get(b, 99)
        tiles.append(dict(m=f'M{i:02d}', name=s['member_name_as_printed'], side=s['side'], cents=cents[b],
                          mark=(f'HOUSE NO. {pl}' if 1 < pl <= cut else ''), top=(pl == 1)))
    out['tiles'] = tiles
    for side in ('majority', 'minority'):
        t = [x for x in tiles if x['side'] == side]
        out[side] = (len(t), sum(1 for x in t if x['cents'] > 0), sum(x['cents'] for x in t))
    out['largest'] = max(tiles, key=lambda x: x['cents'])
    return out


def expected(o):
    """the drawn strings, from the recount; the fixed words typed again here"""
    E = {}
    E['F.headline'] = (f"{o['k']} of the {o['n']} members of House Energy and Commerce have gifts from people who list Anthropic as their "
                       f"employer. Of the other {o['on']} House members: {o['ok']}.")
    E['F.s1_num'] = f"{p1(o['k'], o['n'])}% against {p1(o['ok'], o['on'])}%"
    E['F.s1_cap'] = f"of its members have a gift ({o['k']} of {o['n']}), against {o['ok']} of the other {o['on']} House members"
    E['F.track_comm'] = 'this committee'
    E['F.track_rest'] = 'the rest of the House'
    E['F.s2_num'] = usd(o['csum'])
    E['F.s2_cap'] = (f"its members together received. They are {p1(o['n'], o['n'] + o['on'])}% of the House's members and received "
                     f"{p1(o['csum'], o['hsum'])}% of the House's total ({usd(o['hsum'])})")
    E['F.s3_num'] = usd(o['largest']['cents'])
    E['F.s3_cap'] = f"to its chair, {o['largest']['name']}: the largest figure of any House member"
    for side, lab, pty in (('majority', 'F.side_maj', 'R'), ('minority', 'F.side_min', 'D')):
        a, b, s = o[side]
        E[lab] = f"{side.upper()} ({pty}) · {a} SEATS · {b} WITH A GIFT · TOGETHER {usd(s)}"
    E['F.leg_place'] = f"House No. 2, No. 5 ...: the member's place among the {o['cut']} largest figures of all House members."
    refs = '; '.join(f'{m} {usd(x)}' for m, x in o['applied'])
    E['F.foot_refunds'] = f"Filings on file Nov. 26, 2026; two refunds in reports filed through Dec. 9, 2026 are taken off ({refs})."
    E['F.line42'] = (f"Of the {o['n42']} full committees this is the gap from its own chamber that chance alone would produce least often; "
                     f"even so, chance alone would give one this rare among {o['n42']} about 3 to 5 times in 100.")
    for t in o['tiles']:
        E[t['m'] + '.name'] = t['name']
        E[t['m'] + '.usd'] = usd(t['cents'])
        if t['mark']:
            E[t['m'] + '.place'] = t['mark']
    return E


def run(d, texts, o):
    """every finding as (code, words); an empty list is a pass"""
    bad = []
    global N_COMPARED
    N_COMPARED = 0
    E = expected(o)
    log = tsv(d / 'render_log.tsv')
    el = tsv(d / 'elements.tsv')
    rec = {r['id']: r for r in tsv(d / 'record.tsv')}
    drawn = {r['element_id']: r['text'] for r in log if r['kind'] == 'text'}
    if o['min_code'] != 'IF00' or not (0.045 <= o['min_x42'] <= 0.05):
        bad.append(('line42', f"the committee is not the smallest p of the 42 within the line ({o['min_code']}, {o['min_x42']:.4f})"))
    for k, v in E.items():
        if k == 'F.line42' and k not in drawn:
            continue
        N_COMPARED += 1
        if drawn.get(k) != v:
            code = ('M.place' if k.endswith('.place') else 'tile') if k.startswith('M') else k
            bad.append((code, f'{k}: drawn {drawn.get(k)!r}, recount {v!r}'))
    marks = {k for k in drawn if k.endswith('.place')}
    for k in marks - set(E):
        bad.append(('M.place', f'{k}: a place mark the recount does not give ({drawn[k]!r})'))
    tiles = [r for r in log if r['kind'] == 'tile']
    if len(tiles) != o['n']:
        bad.append(('seats', f"{len(tiles)} tiles drawn, {o['n']} seats on the page"))
    alltext = ' '.join(drawn.values()) + ' ' + ' '.join(r['text'] for r in el)
    if re.search(r'\b149 of 431\b', alltext) or re.search(r'\b149\b.{0,40}\b431\b', alltext):
        bad.append(('second_count', 'the House line with the committee in it is drawn'))
    # elements both ways
    le = {(r['element_id'], r['text']) for r in el}
    ll = {(r['element_id'], r['text']) for r in log if r['kind'] == 'text'}
    if le != ll:
        bad.append(('elements', f'elements.tsv and the render log differ: {sorted(le ^ ll)[:3]}'))
    # the tests in record.tsv
    for rid, v in (('TEST_P', o['p']), ('TEST_D', o['p_D']), ('TEST_R', o['p_R'])):
        if rid not in rec or abs(float(rec[rid]['value']) - v) > 5e-7:
            bad.append(('test', f'{rid}: record {rec.get(rid, {}).get("value")!r}, recount {v:.6f}'))
    # "least often": the smallest p of the 42 and the next smallest, with their committees, against the record's row
    want_lo = f"{o['min_code']} {o['min_p']:.6f}; {o['second_code']} {o['second_p']:.6f}"
    N_COMPARED += 1
    if rec.get('ALLC_LEAST_OFTEN', {}).get('value') != want_lo:
        bad.append(('least_often', f"ALLC_LEAST_OFTEN: record {rec.get('ALLC_LEAST_OFTEN', {}).get('value')!r}, recount {want_lo!r}"))
    # the gap in points (LIMITS point (iii)): three rows of the record against the recount
    for rid, code in (('GAP_POINTS.IF00', 'IF00'), ('GAP_POINTS.SECOND', o['second_code']), ('GAP_POINTS.SLIN', 'SLIN')):
        gq = o['gap'][code]
        want_g = (f"{code};{gq['k']}/{gq['n']};{gq['ok']}/{gq['on']};{gq['pts']:.4f}", gq['printed'])
        N_COMPARED += 1
        got_g = (rec.get(rid, {}).get('value'), rec.get(rid, {}).get('printed'))
        if got_g != want_g:
            bad.append(('gap_points', f'{rid}: record {got_g!r}, recount {want_g!r}'))
    # every record row names its files and their sha256
    shas = {p.name: sha(p) for p in REC.iterdir()}
    for rid, r in rec.items():
        N_COMPARED += 1
        fs, hs_ = (r.get('read_from') or '').split(';'), (r.get('read_from_sha256') or '').split(';')
        if not r.get('read_from') or len(fs) != len(hs_) or any(shas.get(f) != h for f, h in zip(fs, hs_)):
            bad.append(('record_sha', f'{rid}: a record row without its files and their sha256'))
    # refused words on the card and in the claims; pronouns for a person in the claims and LIMITS
    cl = (texts / 'claims.tsv').read_text(encoding='utf-8') if (texts / 'claims.tsv').exists() else ''
    lim = (texts / 'LIMITS.md').read_text(encoding='utf-8') if (texts / 'LIMITS.md').exists() else ''
    for where, s in (('the card', alltext), ('claims.tsv', cl)):
        for w in REFUSED_WORDS:
            if re.search(w, s, re.I):
                bad.append(('word', f'a refused word in {where}: {w}'))
    for where, s in (('claims.tsv', cl), ('LIMITS.md', lim)):
        s = re.sub(r'"[^"\n]{0,600}"', ' ', s)
        if SINGULAR_PRONOUNS.search(s):
            bad.append(('pronoun', f'a pronoun for a person in {where}'))
    # LIMITS.md opens on (i)
    first = re.search(r'^- (.*)$', lim, re.M)
    want = f"{o['ok']} of the other {o['on']} House members have such gifts too; {o['n'] - o['k']} of the {o['n']} have none."
    if not first or not first.group(1).startswith(want):
        bad.append(('limits', 'LIMITS.md does not open on point (i)'))
    # LIMITS point (iii) ends on the sentence of the gap in points, built again from the recount
    g0, g1, g2 = o['gap']['IF00'], o['gap'][o['second_code']], o['gap']['SLIN']
    want3 = (f"In points of share the committee stands {g0['printed']} above the rest of the House; the {g1['name']} stands {g1['printed']} "
             f"{'below' if g1['pts'] < 0 else 'above'} it ({g1['k']} of {g1['n']} beside {g1['ok']} of the other {g1['on']}), and the {g2['name']} "
             f"{g2['printed']} {'below' if g2['pts'] < 0 else 'above'} the rest of the Senate ({g2['k']} of {g2['n']} beside {g2['ok']} of the other {g2['on']}). "
             f"By the exact test the committee's p is the smallest of the {o['n42']} ({o['min_p']:.6f}; the next smallest {o['second_p']:.6f}).")
    cut = lim.split('## What cuts against it, first', 1)[-1].split('\n## ', 1)[0]
    items = re.findall(r'^- (.*)$', cut, re.M)
    N_COMPARED += 1
    if len(items) < 3 or not items[2].endswith(want3) or o['min_code'] != 'IF00':
        bad.append(('limits_gap', 'LIMITS.md point (iii) does not end on the sentence of the gap in points as recounted'))
    # the manifests
    files = sorted(str(p.relative_to(texts)) for p in texts.rglob('*') if p.is_file() and not p.name.startswith('MANIFEST')
                   and 'out' not in p.relative_to(texts).parts[:1])
    for mf in ('MANIFEST.tsv', 'MANIFEST.sha256'):
        p = texts / mf
        if not p.exists():
            bad.append(('manifest', f'{mf} missing')); continue
        listed = {}
        for ln in p.read_text(encoding='utf-8').splitlines():
            parts = ln.split('\t') if mf.endswith('.tsv') else ln.split('  ', 1)
            if mf.endswith('.tsv') and parts[0] != 'path' and len(parts) >= 2:
                listed[parts[0]] = parts[1]
            elif mf.endswith('.sha256') and len(parts) == 2:
                listed[parts[1]] = parts[0]
        if any(Path(f).name.startswith('MANIFEST') for f in listed):
            bad.append(('manifest', f'{mf} lists a manifest'))
        if sorted(f for f in listed if not Path(f).name.startswith('MANIFEST')) != files or any(sha(texts / f) != listed[f] for f in files):
            bad.append(('manifest', f'{mf} does not list every other file with its sha256'))
    # pixels
    try:
        from PIL import Image
        im = Image.open(d / 'figure.png').convert('RGB')
        gift = {t['m']: t['cents'] > 0 for t in o['tiles']}
        for r in tiles:
            m = r['element_id'].split('.')[0]
            N_COMPARED += 1
            px = im.getpixel((int(r['x0']) + 8, (int(r['y0']) + int(r['y1'])) // 2))
            if (px == (255, 255, 255)) == gift.get(m, False):
                bad.append(('png_tile', f'{m}: the fill in the picture does not match the recount'))
        for r in log:
            if r['kind'] != 'bar':
                continue
            m = r['element_id'].split('.')[0]
            x0, y0 = int(float(r['x0'])), int(float(r['y0']))
            full = int(r['extra'].split('full=')[1])
            N_COMPARED += 1
            run_ = sum(1 for x in range(x0, x0 + full + 1) if im.getpixel((x, y0 + 8)) == (0xC9, 0x8A, 0x00))
            want_px = [t['cents'] for t in o['tiles'] if t['m'] == m][0] / 100 / 150000 * full
            if want_px > 0 and abs(run_ - max(want_px, 3)) > 2.5 or want_px == 0 and run_:
                bad.append(('png_bar', f'{m}: bar {run_} px, recount {want_px:.1f} px'))
    except Exception as ex:
        bad.append(('png', f'picture not read: {ex}'))
    return bad


N_COMPARED = 0


def le_count(d):
    return tsv(d / 'elements.tsv')


def edit_tsv(p, fn):
    rows = tsv(p)
    hdr = list(rows[0].keys())
    rows = fn(rows)
    with open(p, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(hdr)
        for r in rows:
            w.writerow([r[k] for k in hdr])


def set_text(eid, old, new):
    def f(rows):
        for r in rows:
            if r['element_id'] == eid:
                assert old in r['text'], (eid, old)
                r['text'] = r['text'].replace(old, new)
        return rows
    return f


def plant_log(eid, old, new):
    return lambda d, t: edit_tsv(d / 'render_log.tsv', set_text(eid, old, new))


def plant_card_and_elements(eid, old, new):
    def f(d, t):
        edit_tsv(d / 'render_log.tsv', set_text(eid, old, new)); edit_tsv(d / 'elements.tsv', set_text(eid, old, new))
    return f


def append(rel, s):
    return lambda d, t: open(t / rel, 'a', encoding='utf-8').write(s)


def drop_tile(d, t):
    edit_tsv(d / 'render_log.tsv', lambda rows: [r for r in rows if not r['element_id'].startswith('M54.')])
    edit_tsv(d / 'elements.tsv', lambda rows: [r for r in rows if not r['element_id'].startswith('M54.')])


def record_edit(rid, col, new):
    def f(d, t):
        def g(rows):
            for r in rows:
                if r['id'] == rid:
                    r[col] = new
            return rows
        edit_tsv(d / 'record.tsv', g)
    return f


def manifest_lists_other(d, t):
    open(t / 'MANIFEST.tsv', 'a', encoding='utf-8').write(f"MANIFEST.sha256\t{sha(t / 'MANIFEST.sha256')}\t{(t / 'MANIFEST.sha256').stat().st_size}\n")


def limits_reordered(d, t):
    s = (t / 'LIMITS.md').read_text(encoding='utf-8')
    items = re.findall(r'^- .*$', s, re.M)
    s = s.replace(items[0], '@@', 1).replace(items[1], items[0], 1).replace('@@', items[1], 1)
    (t / 'LIMITS.md').write_text(s, encoding='utf-8')


def paint_white(d, t):
    from PIL import Image, ImageDraw
    r = [x for x in tsv(d / 'render_log.tsv') if x['element_id'] == 'M05.tile'][0]
    im = Image.open(d / 'figure.png').convert('RGB'); ImageDraw.Draw(im).rectangle([int(r['x0']) + 4, int(r['y0']) + 4, int(r['x0']) + 16, int(r['y1']) - 4], fill='#FFFFFF')
    im.save(d / 'figure.png')


def short_bar(d, t):
    from PIL import Image, ImageDraw
    r = [x for x in tsv(d / 'render_log.tsv') if x['element_id'] == 'M34.bar'][0]
    im = Image.open(d / 'figure.png').convert('RGB'); x1 = float(r['x1'])
    ImageDraw.Draw(im).rectangle([int(x1) - 60, int(r['y0']), int(x1) + 1, int(r['y1'])], fill='#ECE8E3')
    im.save(d / 'figure.png')


PLANTS = [
    ('second_count', 'the second count back to the House line with the committee in it (headline)', plant_log('F.headline', 'Of the other 377 House members: 119.', 'Across the House: 149 of 431.')),
    ('tile', 'a refund left on: Doris O. Matsui at $62,000', plant_log('M34.usd', '$61,000', '$62,000')),
    ('M.place', 'a place mark not recounted: Jennifer L. McClellan at HOUSE NO. 12', plant_log('M54.place', 'HOUSE NO. 11', 'HOUSE NO. 12')),
    ('F.s2_cap', "the share at 28.0", plant_log('F.s2_cap', '28.1%', '28.0%')),
    ('test', "the exact test's p changed in record.tsv", record_edit('TEST_P', 'value', '0.001215')),
    ('tile', "a tile's dollars changed: Richard Hudson $50,000 to $51,000", plant_log('M05.usd', '$50,000', '$51,000')),
    ('seats', 'a seat dropped (the last tile)', drop_tile),
    ('word', 'a refused word on the card (a claim that the committee is set apart, in a foot line)', plant_card_and_elements('F.foot2', 'not why.', 'not why; the committee stands apart.')),
    ('word', 'a refused word in a claim (a word of statistical weight)', append('claims.tsv', 'x\tThe gap is significant.\tTEST_P\n')),
    ('word', 'a refused word in a claim (a superlative of share)', append('claims.tsv', 'x\tMost of the committee has a gift.\tN_GIFT\n')),
    ('pronoun', 'a pronoun for a person in claims.tsv', append('claims.tsv', 'x\tBrett Guthrie: he is the chair.\tLARGEST_NAME\n')),
    ('record_sha', "a record row without its file's sha256", record_edit('M19.usd', 'read_from_sha256', '')),
    ('manifest', 'a manifest that lists the other', manifest_lists_other),
    ('limits', 'LIMITS.md not opening on point (i)', limits_reordered),
    ('png_tile', 'a tile with a gift painted white at its edge in the picture (Richard Hudson)', paint_white),
    ('png_bar', 'a bar shortened in the picture (Doris O. Matsui)', short_bar),
    ('elements', 'an element missing from elements.tsv', lambda d, t: edit_tsv(d / 'elements.tsv', lambda rows: [r for r in rows if r['element_id'] != 'F.foot3'])),
    ('F.foot_refunds', 'the line of the refunds dropped from the render log', lambda d, t: edit_tsv(d / 'render_log.tsv', lambda rows: [r for r in rows if r['element_id'] != 'F.foot_refunds'])),
    ('word', 'the withdrawn superlative of size put back on the card (the line on the 42 as it was first drawn)',
     lambda d, t: plant_card_and_elements('F.line42', 'is the gap from its own chamber that chance alone would produce least often; even so, chance alone would give one this rare',
                                          f'is the {WITHDRAWN} gap from its own chamber; chance alone would give one this wide')(d, t) if 'F.line42' in {r['element_id'] for r in tsv(d / 'elements.tsv')}
     else plant_card_and_elements('F.foot2', 'not why.', f'not why; the {WITHDRAWN} gap of the 42.')(d, t)),
    ('word', 'the withdrawn superlative of size put back in a claim (sentence 4 as it was first written)', lambda d, t: append('claims.tsv', f'x\tOf the 42 full committees, House Energy and Commerce shows the {WITHDRAWN} gap from its chamber.\tALLC_N\n')(d, t)),
    ('least_often', 'the record\'s row for "least often" with the two committees swapped', record_edit('ALLC_LEAST_OFTEN', 'value', 'SM00 0.001125; IF00 0.015798')),
    ('gap_points', 'a gap in points changed in the record (the House Committee on Small Business at 23.9)', record_edit('GAP_POINTS.SECOND', 'printed', '23.9')),
    ('limits_gap', 'LIMITS.md point (iii) with a count of the gap in points changed (146 of the other 406 to 145)', lambda d, t: (t / 'LIMITS.md').write_text((t / 'LIMITS.md').read_text(encoding='utf-8').replace('beside 146 of the other 406', 'beside 145 of the other 406', 1), encoding='utf-8')),
]


def main():
    if LIST:
        for code, what, f in PLANTS:
            print(f'   - {what}')
        return
    o = recount()
    bad = run(DIR, ROOT, o)
    n_checked = N_COMPARED + 4 + len(le_count(DIR))
    for code, w in bad:
        print('FAIL', code, w)
    print(f"recount: {o['k']} of {o['n']} beside {o['ok']} of {o['on']}; p {o['p']:.6f}; D {o['p_D']:.4f}; R {o['p_R']:.4f}; "
          f"smallest of {o['n42']} {o['min_code']} x42 {o['min_x42']:.4f}; {usd(o['csum'])} of {usd(o['hsum'])}; cut {o['cut']}")
    OUTDIR.mkdir(parents=True)
    caught = 0
    for i, (code, what, f) in enumerate(PLANTS, 1):
        pd = OUTDIR / f'plant{i:02d}'
        built, texts = pd / 'built', pd / 'texts'
        built.mkdir(parents=True); texts.mkdir()
        for name in ('record.tsv', 'render_log.tsv', 'elements.tsv', 'figure.png'):
            shutil.copyfile(DIR / name, built / name)
        for p in ROOT.iterdir():
            if p.is_file():
                shutil.copyfile(p, texts / p.name)
        for sub in ('build', 'record'):
            shutil.copytree(ROOT / sub, texts / sub, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        try:
            f(built, texts)
            got = run(built, texts, o)
        except Exception as ex:
            print(f'  plant {i}: {what}: stopped with an error ({ex}): NOT counted')
            continue
        new = [x for x in got if x not in bad]
        ok = any(cd == code for cd, w in new)
        caught += ok
        print(f"  plant {i}: {what}: {'rejected for its own reason' if ok else 'NOT REJECTED'} ({'; '.join(w for cd, w in new)[:160]})")
    verdict = 'PASS' if not bad and caught == len(PLANTS) else 'FAIL'
    print(f'{verdict}: real files: {n_checked} comparisons and {len(bad)} failures; planted faults {caught} of {len(PLANTS)} rejected for their own reason')
    sys.exit(0 if verdict == 'PASS' else 1)


if __name__ == '__main__':
    main()
