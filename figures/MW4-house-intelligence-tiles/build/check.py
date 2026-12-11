#!/usr/bin/env python3
"""A second route: recounts from the seat table record/hpsci_panel_dec10.tsv in whole cents and compares with what was
drawn on the two forms of the card (figure.html, figure_dark.html), their elements tables and, when present, the boxes
measured in the rendered pages (layout.tsv, layout_dark.tsv). Then it plants faults, one at a time, in copies of those
files and of the tables, and counts how many it rejects. A planted fault that makes the script crash is counted as not
caught.

Usage: python3 -I -B build/check.py --dir DIR      (DIR holds the pages, elements tables and layout tables)
Last line: check: PASS (...) or check: FAIL (...)."""
import argparse, copy, csv, hashlib, html.parser, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
CLAIM_SHA = '0cb56c382b86bb22f77b7b7c7561da3a2b4c3366d6306f0ef52ce0bad585648f'
CH = (('E', 'E_employees_usd'), ('P', 'P_anthropac_usd'), ('L', 'L_lobbyists_usd'))
SHY = '­'
FORMS = (('figure.html', 'elements.tsv', 'layout.tsv'), ('figure_dark.html', 'elements_dark.tsv', 'layout_dark.tsv'))
COLOURS = {'light': dict(ground='#F6F4EF'), 'dark': dict(ground='#111214')}


def cents(v):
    v = (v or '0').strip()
    d, _, c = v.partition('.')
    return int(d) * 100 + int((c + '00')[:2])


def usd(c):
    return f'${c // 100:,}' if c % 100 == 0 else f'${c // 100:,}.{c % 100:02d}'


def usd2(c):
    return f'${c // 100:,}.{c % 100:02d}'


def read_tsv_plain(p):
    lines = pathlib.Path(p).read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


class Page(html.parser.HTMLParser):
    """Collects every span[data-el] with its text, the tile it sits in, and every tile's attributes and classes."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.spans, self.tiles, self.order = [], {}, {}, []
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        tile = a.get('data-tile')
        if tile:
            self.tiles[tile] = dict(cls=a.get('class', ''), on=a.get('data-on'), row=a.get('data-row'), ids=[])
        self.stack.append((tag, tile))
        if tag == 'span' and 'data-el' in a:
            self.cur = a['data-el']
            enclosing = [t for _g, t in self.stack if t]
            self.spans[self.cur] = dict(text='', tile=enclosing[-1] if enclosing else '')
            self.order.append(self.cur)
            if enclosing:
                self.tiles[enclosing[-1]]['ids'].append(self.cur)

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()
        if tag == 'span':
            self.cur = None

    def handle_data(self, d):
        if self.cur:
            self.spans[self.cur]['text'] += d


def parse(text):
    p = Page()
    p.feed(text)
    return p


def lum(hexc):
    hexc = hexc.lstrip('#')
    rgb = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def rgb_hex(s):
    m = re.match(r'rgba?\((\d+), (\d+), (\d+)', s or '')
    return '#%02X%02X%02X' % tuple(int(x) for x in m.groups()) if m else None


def problems(st):
    """st: dict with 'table', 'record', 'texts', 'sources', 'forms' -> list of (form name, page text, elements rows, layout rows or None)."""
    P = []
    add = lambda code, msg: P.append(f'{code}: {msg}')
    rows = [r for r in st['table'] if r['in_study'] == 'yes']
    rec, txt = st['record'], st['texts']
    on = lambda r: any(cents(r[c]) > 0 for _k, c in CH)
    n_vote, n_any = len(rows), sum(1 for r in rows if on(r))
    maj = [r for r in rows if r['side'] == 'majority']
    mnr = [r for r in rows if r['side'] == 'minority']
    sums = {k: sum(cents(r[c]) for r in rows) for k, c in CH}
    ns = {k: sum(1 for r in rows if cents(r[c]) > 0) for k, c in CH}
    # the record's counts against the recount
    for i, v in (('N_VOTING', n_vote), ('N_ANY', n_any), ('N_MAJ', len(maj)), ('N_MIN', len(mnr)), ('E_N', ns['E']), ('P_N', ns['P']), ('L_N', ns['L'])):
        if int(rec[i]['value']) != v:
            add('COUNT', f'record {i} {rec[i]["value"]} against the recount {v}')
    for k in 'EPL':
        if cents(rec[f'{k}_SUM']['value']) != sums[k]:
            add('TOTAL', f'record {k}_SUM {rec[k + "_SUM"]["value"]} against the recount {usd2(sums[k])}')
    if any(r['party'] != 'R' for r in maj) or any(r['party'] != 'D' for r in mnr):
        add('PARTY', 'a block holds a member of the other party')
    claim = txt['CLAIM']['text']
    if hashlib.sha256(claim.encode('utf-8')).hexdigest() != CLAIM_SHA:
        add('CLAIM', 'record/tiles_text.tsv CLAIM is not the string of sha256 ' + CLAIM_SHA[:12])
    if [c['sentence'] for c in st['claims']] != [claim]:
        add('CLAIM', 'claims.tsv does not hold the claim, and only it, character for character')
    for c in st['claims']:
        for i in (x.strip() for x in c['rests_on'].split(';')):
            if not (i in rec or i in {s_['source_id'] for s_ in st['sources']} or (i.startswith('figure:') and i[7:] in {r['element_id'] for r in st['forms'][0][2]})):
                add('CLAIM', f'claims.tsv cites {i}, which is no record row, source or element')
    # the held session's own source row
    s9 = [s for s in st['sources'] if s['source_id'] == 'S9']
    if not (s9 and 'intelligence.house.gov/2026/12/10/chairman-crawford-statement-on-jensen-huang-testimony-before-house-intel-committee/' in s9[0]['public_address']
            and 'December 10, 2026' in s9[0]['how_to_get_it_and_what_it_gives']
            and 'released the following statement after NVIDIA CEO Jensen Huang testified in a classified hearing before the committee.' in s9[0]['how_to_get_it_and_what_it_gives']):
        add('SOURCE_HELD', 'sources.tsv has no row S9 with the committee page of Dec. 10, its date and its sentence')
    seen_forms = []
    for form, page_text, elrows, layout in st['forms']:
        pg = parse(page_text)
        S = {i: d['text'] for i, d in pg.spans.items()}
        clean = {i: t.replace(SHY, '') for i, t in S.items()}
        seen_forms.append((form, [dict(r) for r in elrows], pg))
        # every text on the page is a row of the elements table and the reverse, with the same text
        E = {r['element_id']: r for r in elrows}
        if set(E) != set(S):
            add('ELEMENT', f'{form}: page and table differ in ids: {sorted(set(E) ^ set(S))[:6]}')
        for i in set(E) & set(S):
            if E[i]['text'] != clean[i]:
                add('ELEMENT', f'{form}: {i} drawn "{clean[i]}" but the table says "{E[i]["text"]}"')
        # the claim: hero + rest + bracket is the string, character for character
        joined = clean.get('hero', '') + clean.get('claim', '') + clean.get('claim_br', '')
        if joined != claim or hashlib.sha256(joined.encode('utf-8')).hexdigest() != CLAIM_SHA:
            add('CLAIM', f'{form}: the drawn claim is not the string of sha256 {CLAIM_SHA[:12]}')
        if clean.get('hero') != f'{n_any} of the {n_vote}':
            add('COUNT', f'{form}: hero "{clean.get("hero")}" against the recount {n_any} of the {n_vote}')
        # tiles
        tiles = pg.tiles
        if len(tiles) != n_vote:
            add('TILE', f'{form}: {len(tiles)} tiles for {n_vote} members')
        by_row = {t['row']: (tid, t) for tid, t in tiles.items()}
        badges = any(re.fullmatch(r'(maj|min)\d\d\.[EPL]', i) for i in S)
        for r in rows:
            tid = f"{'maj' if r['side'] == 'majority' else 'min'}{int(r['seat_on_clerk_page']):02d}"
            t = tiles.get(tid)
            if t is None:
                add('TILE', f'{form}: no tile for {r["member"]}')
                continue
            given, _s, sur = r['member'].rpartition(' ')
            if clean.get(tid + '.nm') != sur:
                add('NAME', f'{form}: {tid} last name "{clean.get(tid + ".nm")}" against "{sur}"')
            if clean.get(tid + '.gv') != f"{given} · {r['state']}":
                add('NAME', f'{form}: {tid} given name and State "{clean.get(tid + ".gv")}" against "{given} · {r["state"]}"')
            if clean.get(tid + '.tt', '') != r['title']:
                add('TITLE', f'{form}: {tid} title "{clean.get(tid + ".tt", "")}" against "{r["title"]}"')
            want_on = on(r)
            if ('on' in t['cls'].split()) != want_on or t['on'] != ('1' if want_on else '0'):
                add('FILL', f'{form}: {r["member"]} drawn {"solid" if "on" in t["cls"].split() else "outlined"}, the table says {"money" if want_on else "none"}')
            if badges:
                for k, c in CH:
                    if clean.get(f'{tid}.{k}') != k:
                        add('BADGE', f'{form}: {tid} badge {k} missing')
                if f'class="b {"f"}" data-badge' in page_text:
                    pass
                continue
            amounts = {i: clean[i] for i in t['ids'] if i.endswith('$')}
            want = {}
            if cents(r['E_employees_usd']) > 0:
                want[tid + '.E$'] = usd(cents(r['E_employees_usd']))
            if cents(r['P_anthropac_usd']) > 0:
                want[tid + '.P$'] = txt['CHIP_PAC']['text'] + ' ' + usd(cents(r['P_anthropac_usd']))
            if cents(r['L_lobbyists_usd']) > 0:
                want[tid + '.L$'] = txt['CHIP_LOB']['text'] + ' ' + usd(cents(r['L_lobbyists_usd']))
            if amounts != want:
                add('AMOUNT', f'{form}: {r["member"]} drawn {amounts} against the table {want}')
            for i in t['ids']:
                if re.search(r'\$0(?![\d,.])', clean[i]):
                    add('ZERO', f'{form}: {i} prints "$0"')
        # the badge states in the fallback form
        if badges:
            for m in re.finditer(r'<div class="b (f|e)" data-badge="([EPL])"><span data-el="(\w+)\.\w">', page_text):
                r = [x for x in rows if f"{'maj' if x['side'] == 'majority' else 'min'}{int(x['seat_on_clerk_page']):02d}" == m.group(3)]
                c = dict(CH)[m.group(2)]
                if r and (m.group(1) == 'f') != (cents(r[0][c]) > 0):
                    add('BADGE', f'{form}: {m.group(3)} badge {m.group(2)} drawn {m.group(1)}')
        # order within each block, and the counts by block
        for side, members in (('majority', maj), ('minority', mnr)):
            grid = re.search(r'<div class="grid" data-side="%s">(.*?)</div></div>(?=<div class="block">|</div><div class="foot">)' % side, page_text, re.S)
            drawn = re.findall(r'data-tile="(\w+)"', grid.group(1)) if grid else []
            seat = lambda r: int(r['seat_on_clerk_page'])
            titled = [r for r in members if r['title']]
            red = sorted((r for r in members if not r['title'] and on(r)), key=lambda r: (-cents(r['E_employees_usd']), seat(r)))
            off = sorted((r for r in members if not r['title'] and not on(r)), key=seat)
            want = [f"{side[:3]}{seat(r):02d}" for r in titled + red + off]
            if drawn != want:
                add('ORDER', f'{form}: {side} tiles in the order {drawn[:6]}..., expected {want[:6]}...')
        if clean.get('kicker') != rec['T_MAST']['value']:
            add('KICKER', f'{form}: kicker "{clean.get("kicker")}" against record T_MAST')
        if clean.get('block_maj') != f'{len(maj)} Republicans' or clean.get('block_min') != f'{len(mnr)} Democrats':
            add('COUNT', f'{form}: block labels "{clean.get("block_maj")}", "{clean.get("block_min")}"')
        # sums and counts of the foot, apart
        if clean.get('sum.E') != usd2(sums['E']) or clean.get('sum.E.to') != f'to {ns["E"]} of the {n_vote}':
            add('TOTAL', f'{form}: "{clean.get("sum.E")}" "{clean.get("sum.E.to")}" against {usd2(sums["E"])} to {ns["E"]} of the {n_vote}')
        if clean.get('sum.P') != f"Anthropic's PAC: {usd2(sums['P'])} to {ns['P']}":
            add('TOTAL', f'{form}: "{clean.get("sum.P")}"')
        if clean.get('sum.L') != f"lobbyists named on its lobbying filings: {usd2(sums['L'])} to {ns['L']}":
            add('TOTAL', f'{form}: "{clean.get("sum.L")}"')
        # merged sums: none for a member (two or more lines), none for the committee
        printed = set()
        for t_ in clean.values():
            for m in re.finditer(r'\$([\d,]+(?:\.\d\d)?)', t_):
                printed.add(cents(m.group(1).replace(',', '')))
        merged = {sum(sums.values()): 'the three sums added'}
        for a, b in (('E', 'P'), ('E', 'L'), ('P', 'L')):
            merged.setdefault(sums[a] + sums[b], f'the sums of {a} and {b} added')
        for r in rows:
            vals = [cents(r[c]) for _k, c in CH if cents(r[c]) > 0]
            if len(vals) >= 2:
                merged.setdefault(sum(vals), f'{r["member"]}: lines added')
                for i in range(len(vals)):
                    for j in range(i + 1, len(vals)):
                        merged.setdefault(vals[i] + vals[j], f'{r["member"]}: two lines added')
        allowed = {cents(r[c]) for r in rows for _k, c in CH} | set(sums.values())
        for c in printed:
            if c in merged and c not in allowed:
                add('MERGED', f'{form}: {usd2(c)} is {merged[c]}')
            elif c not in allowed:
                add('MERGED', f'{form}: {usd2(c)} is no cell and no sum of the table')
        # key, roster, fair, sources, words
        for i, tid in (('key.solid', 'K_SOLID'), ('key.outline', 'K_OUTLINE')):
            if clean.get(i) != txt[tid]['text']:
                add('KEY', f'{form}: {i} "{clean.get(i)}"')
        if not badges:
            for i, tid in (('key.large', 'K_LARGE'), ('key.pac', 'K_PAC'), ('key.lob', 'K_LOB')):
                if clean.get(i) != txt[tid]['text']:
                    add('KEY', f'{form}: {i} "{clean.get(i)}"')
        for word, where in (('people who list Anthropic as their employer', 'key.large' if not badges else 'key.E'), ("Anthropic's PAC", 'key.pac' if not badges else 'key.P'),
                            ('lobbyists named on its lobbying filings', 'key.lob' if not badges else 'key.L')):
            if word not in clean.get(where, ''):
                add('KEY', f'{form}: the key lacks "{word}"')
        if 'Solid' not in clean.get('key.solid', '') or 'Outlined' not in clean.get('key.outline', ''):
            add('KEY', f'{form}: the key does not say solid and outlined in words')
        roster = f"Roster: the Clerk of the House, Dec. 7. Also on it, not among the {n_vote}: the delegate {rec['DELEGATE']['value']} (outside the study) and one vacancy."
        if clean.get('roster') != roster:
            add('ROSTER_LINE', f'{form}: "{clean.get("roster")}"')
        if clean.get('fair') != rec['Q_FAIR']['value'] or 'filings on file as of Nov. 26' not in joined:
            add('FAIR', f'{form}: "{clean.get("fair")}"')
        if clean.get('sources') != f"Sources: the Clerk of the House; FEC and LD-203 filings; {rec['Q_REPO']['value']}":
            add('SOURCES', f'{form}: "{clean.get("sources")}"')
        alltext = ' '.join(clean.values())
        for bad in ('Thursday', 'hears', 'goes before', 'will testify', 'questions Nvidia'):
            if re.search(r'\b' + re.escape(bad) + r'\b', alltext):
                add('TENSE', f'{form}: "{bad}" is drawn')
        for bad in ('Anthropic gave', 'Anthropic employees', 'from Anthropic\'s side'):
            if bad in alltext:
                add('WORDING', f'{form}: "{bad}" is drawn')
        if re.search(r'\b(he|she|his|her|hers|him|himself|herself|they|them|theirs)\b', alltext, re.I) or \
                len(re.findall(r'\btheir\b', alltext, re.I)) != len(re.findall(r'people who list Anthropic as their employer', alltext)):
            add('PRONOUN', f'{form}: a pronoun is drawn')
        # the rendered page
        if layout is not None:
            L = layout
            texts = [b for b in L if b['kind'] == 'text']
            tiles_b = {b['id']: b for b in L if b['kind'] == 'tile'}
            page_b = [b for b in L if b['kind'] == 'page'][0]
            card = [b for b in L if b['kind'] == 'card'][0]
            if float(page_b['w']) > 3000 or float(page_b['h']) > 3000:
                add('LAYOUT', f'{form}: the page is {page_b["w"]} by {page_b["h"]}, more than 3000')
            f = lambda b, k: float(b[k])
            for b in texts:
                x0, y0, x1, y1 = f(b, 'x'), f(b, 'y'), f(b, 'x') + f(b, 'w'), f(b, 'y') + f(b, 'h')
                if x0 < f(card, 'x') - .5 or y0 < 0 or x1 > f(card, 'x') + f(card, 'w') + .5 or y1 > f(card, 'y') + f(card, 'h') + .5:
                    add('LAYOUT', f'{form}: {b["id"]} leaves the card ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})')
                if b['tile']:
                    t = tiles_b[b['tile']]
                    if x0 < f(t, 'x') or x1 > f(t, 'x') + f(t, 'w') or y0 < f(t, 'y') or y1 > f(t, 'y') + f(t, 'h'):
                        add('LAYOUT', f'{form}: {b["id"]} leaves its tile')
                fp = f(b, 'font_px')
                floor = 400 if b['id'] == 'hero' else 84 if b['id'].endswith('.nm') else 80 if b['id'] == 'claim' else 44
                if fp < floor:
                    add('SIZE', f'{form}: {b["id"]} is {fp} pixels, under {floor}')
            for i in range(len(texts)):
                a = texts[i]
                for j in range(i + 1, len(texts)):
                    b = texts[j]
                    if a['id'] == b['id']:
                        continue
                    ox = min(f(a, 'x') + f(a, 'w'), f(b, 'x') + f(b, 'w')) - max(f(a, 'x'), f(b, 'x'))
                    oy = min(f(a, 'y') + f(a, 'h'), f(b, 'y') + f(b, 'h')) - max(f(a, 'y'), f(b, 'y'))
                    if ox > 1 and oy > 1 and not ({a['id'], b['id']} <= {'hero', 'kicker'} and False):
                        add('OVERLAP', f'{form}: {a["id"]} and {b["id"]} overlap by {ox:.0f} by {oy:.0f}')
            if sum(1 for b in texts if b['id'] == 'claim_br') != 1:
                add('BRACKET', f'{form}: the claim\'s bracket is not on one line')
            # solid tiles: one size, one red; outlined tiles: no fill
            red = [t for t in tiles_b.values() if t['tile'] == '1']
            off = [t for t in tiles_b.values() if t['tile'] == '0']
            sizes = {(round(float(t['w'])), round(float(t['h']))) for t in red}
            if len(sizes) != 1 or len({t['bg'] for t in red}) != 1:
                add('SAMEFILL', f'{form}: solid tiles of {len(sizes)} sizes and {len({t["bg"] for t in red})} fills')
            if any(t['bg'] != 'rgba(0, 0, 0, 0)' for t in off):
                add('SAMEFILL', f'{form}: an outlined tile has a fill')
            if len(red) != n_any or len(off) != n_vote - n_any:
                add('FILL', f'{form}: {len(red)} solid and {len(off)} outlined tiles drawn, recount {n_any} and {n_vote - n_any}')
            # contrast of every text against what is behind it
            for b in texts:
                fg, bg = rgb_hex(b['color']), rgb_hex(b['bg'])
                if fg and bg:
                    need = 3.0 if b['id'] == 'hero' else 4.5
                    if ratio(fg, bg) < need:
                        add('CONTRAST', f'{form}: {b["id"]} {fg} on {bg} is {ratio(fg, bg):.2f} to 1, under {need}')
    # the two forms hold the same elements
    if len(seen_forms) == 2:
        (fa, ea, pa), (fb, eb, pb) = seen_forms
        if ea != eb:
            add('FORMS', f'{fa} and {fb} hold different elements ({len(ea)} and {len(eb)} rows)')
        if pa.order != pb.order or {k: v['text'] for k, v in pa.spans.items()} != {k: v['text'] for k, v in pb.spans.items()}:
            add('FORMS', f'{fa} and {fb} draw different texts')
    return P


def load(d):
    d = pathlib.Path(d)
    with open(ROOT / 'record.tsv', encoding='utf-8', newline='') as fh:
        rec = {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}
    with open(ROOT / 'sources.tsv', encoding='utf-8', newline='') as fh:
        sources = list(csv.DictReader(fh, delimiter='\t'))
    forms = []
    for page, el, lay in FORMS:
        with open(d / el, encoding='utf-8', newline='') as fh:
            elrows = list(csv.DictReader(fh, delimiter='\t'))
        layout = None
        if (d / lay).exists():
            with open(d / lay, encoding='utf-8', newline='') as fh:
                layout = list(csv.DictReader(fh, delimiter='\t'))
        forms.append((page, (d / page).read_text(encoding='utf-8'), elrows, layout))
    texts = {r['id']: r for r in read_tsv_plain(ROOT / 'record' / 'tiles_text.tsv')}
    claims = read_tsv_plain(ROOT / 'claims.tsv')
    return dict(claims=claims, table=read_tsv_plain(ROOT / 'record' / 'hpsci_panel_dec10.tsv'), record=rec, texts=texts, sources=sources, forms=forms)


def plant(st, what):
    """Returns a changed copy of the state; each changes something the card prints or the record it rests on."""
    s = copy.deepcopy(st)
    pg = lambda i: s['forms'][i]

    def edit_page(i, a, b, n=1):
        name, text, el, lay = s['forms'][i]
        assert text.count(a) >= 1, (what, a)
        s['forms'][i] = (name, text.replace(a, b, n), el, lay)

    def edit_el(i, eid, newtext):
        for r in s['forms'][i][2]:
            if r['element_id'] == eid:
                r['text'] = newtext

    if what == 'amount':          # one tile's amount changed on both forms and in their tables
        for i in (0, 1):
            edit_page(i, '<span data-el="maj01.E$">$45,500</span>', '<span data-el="maj01.E$">$45,600</span>'); edit_el(i, 'maj01.E$', '$45,600')
    elif what == 'cents':         # Perry's cents dropped
        for i in (0, 1):
            edit_page(i, '<span data-el="maj09.E$">$5,357.14</span>', '<span data-el="maj09.E$">$5,357</span>'); edit_el(i, 'maj09.E$', '$5,357')
    elif what == 'outlined':      # a red tile drawn outlined
        for i in (0, 1):
            edit_page(i, '<div class="tile on" data-tile="maj12" data-on="1"', '<div class="tile off" data-tile="maj12" data-on="0"')
    elif what == 'dropped':       # a member dropped from both forms
        for i in (0, 1):
            name, text, el, lay = s['forms'][i]
            text = re.sub(r'<div class="tile off" data-tile="min11".*?</div></div>', '', text, count=1, flags=re.S)
            s['forms'][i] = (name, text, [r for r in el if not r['element_id'].startswith('min11.')], lay)
    elif what == 'hero15':
        for i in (0, 1):
            edit_page(i, '<span data-el="hero">14 of the 25</span>', '<span data-el="hero">15 of the 25</span>'); edit_el(i, 'hero', '15 of the 25')
    elif what == 'hears':
        for i in (0, 1):
            edit_page(i, 'the committee that heard Jensen Huang', 'the committee that hears Jensen Huang')
            for r in s['forms'][i][2]:
                if r['element_id'] == 'claim':
                    r['text'] = r['text'].replace('heard', 'hears')
    elif what == 'merged_total':  # a merged sum added to the foot of both forms
        for i in (0, 1):
            edit_page(i, '<span data-el="sum.E">$261,892.14</span>', '<span data-el="sum.E">$261,892.14</span><span data-el="sum.all">$300,392.14</span>')
            s['forms'][i][2].append(dict(s['forms'][i][2][0], element_id='sum.all', text='$300,392.14'))
    elif what == 'merged_member':  # Crawford's three lines added, printed on the tile
        for i in (0, 1):
            edit_page(i, '<span data-el="maj01.E$">$45,500</span>', '<span data-el="maj01.E$">$45,500</span><span data-el="maj01.all">$50,000</span>')
            s['forms'][i][2].append(dict(s['forms'][i][2][0], element_id='maj01.all', text='$50,000'))
    elif what == 'zero':          # "$0" drawn on Tenney's tile
        for i in (0, 1):
            edit_page(i, '<span data-el="maj14.gv">', '<span data-el="maj14.E$">$0</span><span data-el="maj14.gv">')
            s['forms'][i][2].append(dict(s['forms'][i][2][0], element_id='maj14.E$', text='$0'))
    elif what == 'pronoun':
        for i in (0, 1):
            name, text, el, lay = s['forms'][i]
            s['forms'][i] = (name, text.replace('<span data-el="maj01.tt">Chairman</span>', '<span data-el="maj01.tt">his Chairman</span>'), el, lay)
            edit_el(i, 'maj01.tt', 'his Chairman')
    elif what == 'dark_dropped':  # an element dropped from the dark form only
        name, text, el, lay = s['forms'][1]
        s['forms'][1] = (name, text.replace('<span data-el="fair">', '<span data-x="fair">'), [r for r in el if r['element_id'] != 'fair'], lay)
    elif what == 'fair':
        for i in (0, 1):
            edit_page(i, 'not a motive.</span>', 'not a reason.</span>'); edit_el(i, 'fair', s['record']['Q_FAIR']['value'].replace('motive', 'reason'))
    elif what == 'roster_gone':
        for i in (0, 1):
            name, text, el, lay = s['forms'][i]
            s['forms'][i] = (name, re.sub(r'<span data-el="roster">.*?</span>', '', text), [r for r in el if r['element_id'] != 'roster'], lay)
    elif what == 'key_gone':      # the lobbyists' wording dropped from the key
        for i in (0, 1):
            name, text, el, lay = s['forms'][i]
            s['forms'][i] = (name, re.sub(r'<span data-el="key.lob">.*?</span>', '', text), [r for r in el if r['element_id'] != 'key.lob'], lay)
    elif what == 'table_cell':    # the seat table changed: Fallon's lobbyists' cell raised by $1
        for r in s['table']:
            if r['member'] == 'Pat Fallon':
                r['L_lobbyists_usd'] = '4501.00'
    elif what == 'sum_p':         # the PAC's sum drawn without what the recount gives
        for i in (0, 1):
            edit_page(i, "Anthropic&#x27;s PAC: $7,500.00 to 5", "Anthropic&#x27;s PAC: $7,500.00 to 6")
            edit_el(i, 'sum.P', "Anthropic's PAC: $7,500.00 to 6")
    elif what == 'order':         # two red tiles swapped
        for i in (0, 1):
            name, text, el, lay = s['forms'][i]
            a = re.search(r'<div class="tile on" data-tile="maj12".*?</div></div>(?=<div class="tile)', text, re.S).group(0)
            b = re.search(r'<div class="tile on" data-tile="maj07".*?</div></div>(?=<div class="tile)', text, re.S).group(0)
            text = text.replace(a, '\0A').replace(b, a).replace('\0A', b)
            s['forms'][i] = (name, text, el, lay)
    elif what == 'overlap':       # a text box moved onto another in the measured layout
        lay = s['forms'][0][3]
        src = [b for b in lay if b['id'] == 'sum.P'][0]
        dst = [b for b in lay if b['id'] == 'sum.E'][0]
        src['x'], src['y'] = dst['x'], dst['y']
    elif what == 'off_card':
        lay = s['forms'][1][3]
        [b for b in lay if b['id'] == 'sources'][0]['y'] = '2990'
    elif what == 'small':
        lay = s['forms'][0][3]
        for b in lay:
            if b['id'] == 'min04.nm':
                b['font_px'] = '70'
    elif what == 'samefill':      # one solid tile drawn in another red
        lay = s['forms'][0][3]
        [b for b in lay if b['kind'] == 'tile' and b['tile'] == '1'][3]['bg'] = 'rgb(160, 16, 46)'
    elif what == 'bracket':       # the bracket measured on two lines
        lay = s['forms'][0][3]
        b = [x for x in lay if x['id'] == 'claim_br'][0]
        lay.append(dict(b, x='70', y=str(float(b['y']) + 60)))
    elif what == 'taller':        # one solid tile measured taller than the others
        lay = s['forms'][1][3]
        t = [b for b in lay if b['kind'] == 'tile' and b['tile'] == '1'][5]
        t['h'] = str(float(t['h']) + 40)
    elif what == 'contrast':      # a grey name made too faint on the light ground
        lay = s['forms'][0][3]
        for b in lay:
            if b['id'] == 'maj02.nm':
                b['color'] = 'rgb(190, 186, 178)'
    elif what == 'badge_flip':    # one badge drawn filled where the table has no money (Cline's P)
        for i in (0, 1):
            edit_page(i, '<div class="b e" data-badge="P"><span data-el="maj12.P">', '<div class="b f" data-badge="P"><span data-el="maj12.P">')
    elif what == 'source_held':
        s['sources'] = [r for r in s['sources'] if r['source_id'] != 'S9']
    elif what == 'kicker':        # the kicker set in the published tense
        for i in (0, 1):
            edit_page(i, 'Huang hearing, Dec. 10</span>', 'Huang hears, Dec. 10</span>'); edit_el(i, 'kicker', 'House Intelligence · Huang hears, Dec. 10')
    elif what == 'claims_tsv':    # the claims table's sentence changed to the published tense
        s['claims'] = [dict(c, sentence=c['sentence'].replace('heard', 'hears')) for c in s['claims']]
    elif what == 'claim_text':    # the claim in the text table changed by one character
        s['texts']['CLAIM'] = dict(s['texts']['CLAIM'], text=s['texts']['CLAIM']['text'].replace('Dec. 10', 'Dec. 11'))
    else:
        raise KeyError(what)
    return s


AMOUNTS_ONLY = ('amount', 'cents', 'merged_member', 'zero', 'key_gone', 'table_cell')   # faults of the amounts form
FAULTS = [
    ('amount', 'AMOUNT', "Crawford's employees' amount drawn $45,600 on both forms"),
    ('cents', 'AMOUNT', "Scott Perry's $5,357.14 drawn $5,357"),
    ('outlined', 'FILL', 'Ben Cline, a member with money, drawn outlined'),
    ('dropped', 'TILE', 'Steve Cohen dropped from both forms'),
    ('hero15', 'COUNT', 'the hero changed to "15 of the 25"'),
    ('hears', 'CLAIM', 'the claim\'s "heard" changed to "hears"'),
    ('merged_total', 'MERGED', 'a merged sum "$300,392.14" added to the foot'),
    ('merged_member', 'MERGED', "Crawford's three lines added ($50,000) printed on the tile"),
    ('zero', 'ZERO', '"$0" drawn on Claudia Tenney\'s tile'),
    ('pronoun', 'PRONOUN', '"his" added to the chairman\'s bar'),
    ('dark_dropped', 'FORMS', 'the line on what a record shows dropped from the dark form only'),
    ('fair', 'FAIR', 'one word of the line on what a record shows changed'),
    ('roster_gone', 'ROSTER_LINE', 'the roster line removed'),
    ('key_gone', 'KEY', "the key's lobbyists wording removed"),
    ('table_cell', 'AMOUNT', "the seat table changed (Pat Fallon's lobbyists' cell +$1), the pages left as they are"),
    ('sum_p', 'TOTAL', "the PAC's count drawn 6 for 5"),
    ('order', 'ORDER', 'two red tiles swapped (Cline and Hill)'),
    ('overlap', 'OVERLAP', 'a measured text box moved onto another'),
    ('off_card', 'LAYOUT', 'the sources line measured below the card'),
    ('small', 'SIZE', 'a last name measured at 70 pixels'),
    ('samefill', 'SAMEFILL', 'one solid tile measured in another red'),
    ('bracket', 'BRACKET', 'the claim\'s bracket measured on two lines'),
    ('taller', 'SAMEFILL', 'one solid tile of the dark form measured 40 pixels taller'),
    ('contrast', 'CONTRAST', 'a grey name measured too faint for its ground'),
    ('badge_flip', 'BADGE', "Ben Cline's PAC badge drawn filled (the fallback form only)"),
    ('source_held', 'SOURCE_HELD', 'the held session\'s source row removed'),
    ('kicker', 'KICKER', 'the kicker changed to "Huang hears"'),
    ('claims_tsv', 'CLAIM', 'the sentence of claims.tsv changed ("heard" to "hears")'),
    ('claim_text', 'CLAIM', 'the claim in record/tiles_text.tsv changed by one character'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    st = load(a.dir)
    has_layout = all(f[3] is not None for f in st['forms'])
    badges = 'data-badge=' in st['forms'][0][1]
    real = problems(st)
    for p in real:
        print('problem:', p)
    caught = 0
    run = 0
    for what, code, desc in FAULTS:
        if not has_layout and what in ('overlap', 'off_card', 'small', 'samefill', 'taller', 'bracket', 'contrast'):
            continue
        if (what in AMOUNTS_ONLY) if badges else (what == 'badge_flip'):
            continue
        run += 1
        try:
            got = problems(plant(st, what))
            ok = any(p.startswith(code + ':') for p in got)
        except Exception as e:      # a crash is not a catch
            ok, got = False, [f'crash {type(e).__name__}: {e}']
        caught += ok
        print(f'planted: {desc}: {"rejected as " + code if ok else "NOT CAUGHT " + str(got[:2])}')
    tiles = sum(1 for _ in re.finditer(r'data-tile=', st['forms'][0][1]))
    verdict = 'PASS' if not real and caught == run else 'FAIL'
    print(f'check: {verdict} ({"the fallback form with badges; " if badges else ""}real-run problems {len(real)}; planted faults rejected {caught} of {run}; tiles per form {tiles}; '
          f'rendered layout compared: {"yes" if has_layout else "no"})')
    return 0 if verdict == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
