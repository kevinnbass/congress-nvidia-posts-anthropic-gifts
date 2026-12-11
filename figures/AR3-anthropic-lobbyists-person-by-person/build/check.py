"""The checks of the three cards. Prints each test and its result; then plants one fault for each condition that a drawing can break and
requires each to be refused for its own condition. Writes only into a new work folder under --work (default: a folder made by tempfile);
removes nothing.
1. The record is made again (build/make_record.py into a new folder) and equals record.tsv, record/*.tsv and quotes.tsv byte for byte.
2. The cards are made again (build/build_cards.py, no browser) and equal elements.tsv and figure_1.html to figure_3.html byte for byte.
3. Every drawn element against its record row: the filed words equal record/positions.tsv drawn_cut and stand, piece by piece and in order,
   in the whole wording as filed; every house or agency drawn is one the report lists, and every mark of card 2 is a row of
   record/ballard_anthropic.tsv (both ways); every count is a value of record.tsv; the rows of card 3 equal record/ballard_anthropic.tsv;
   the chip clients equal record/chip_clients.tsv; every quotation is found in quotes.tsv, and each quotation of quotes.tsv drawn from a
   saved lda.gov page is found again, character for character, in that page (record/lda/).
4. The conditions, on every card (rules() below; the same rules run over the texts): (a) no count of 13 without its rule, base and the line
   that it is another list; (b) "NSA" not spelled out; (c) no card or line for KIRSTEN CHADWICK or WILLIAM KIRK BLALOCK; (d) no council
   member counted; (e) no filed post reworded into an office or a rank, and every quotation found in its source; (f) the two sentences
   on every card, word for word; (g) no verb that ties a person to an agency; (h) "of 68" only with its base; (i) no word of sequence or
   cause beside the two dates; (j) the chip clients on card 3 with their issue words, and no news quotation over 14 words; (k) no LD-203
   money and no dollar figure but the income as filed; (l) no pronoun for a person, and "not found" for official dates of service.
5. Emphasis: one size in every repeated group of elements; card 2's rows in the order first listed, then as the report prints them,
   said on the card; card 3's box in the order of record/issue_terms.tsv; every red word on both sides (a filed post and a house or
   agency the same report lists), said in words on the card, or a record count, as elements.tsv red_basis says.
6. The firm's side (condition m): counted again here, by this script's own code, from the 47 saved pages of the firm's 2026 filings, and
   compared with record.tsv, record/firm_side.tsv, record/issue_terms.tsv, the lines on cards 1 to 3 and the tables in LIMITS.md.
7. claims.tsv: each sentence rests on rows that hold its facts (quotations, dates, counts, names as filed), and on no row that holds none.
8. The pages not copied here (Anthropic's page, the firm's two pages, the ICIJ article): no saved copy of them and no web page stands in
   the entry; with --pages, a folder holding their saved copies (found by sha256), every quotation of them is found in the saved copy,
   and for the article and each of the firm's pages at most 14 words are counted over all files of the entry and of the texts handed
   with it (--texts), each passage once: every word of a quotation marked as taken from the page (quotes.tsv, or a passage in double
   quotation marks found in the page), whatever its length; and every other run of 7 or more words in a row shared with the page.
   Not counted: addresses; a run that holds a house's or agency's name as the saved filings print it, or that stands whole in a saved
   filing of the entry; runs of 4 to 6 words outside a marked quotation, which are printed for the eye. Plants: a 15-word run of each
   page, a quotation of each with one word changed, a quotation marked as from each in pieces of four words (all refused), and a run of
   six words not in quotation marks (not counted). Without --pages it prints that these were not tested. Each plant is printed by its
   kind, never by its words.
9. Every row of the record tables names the files it was read from by their sha256 (column read_from_sha256); an empty cell is refused.
10. The two manifests: each lists every file of the entry but the two manifests, by its sha256; neither lists the other. Plants: each
   manifest listing the other, and a file left out, are refused.
Usage: python3 -I -B build/check.py [--work <new folder>] [--pages <folder of saved copies>] [--texts <folder of the texts>]
Last line: "check: PASS" or "check: FAIL"."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import make_record as M  # noqa: E402

RECORD_FILES = ['record.tsv', 'record/reports.tsv', 'record/ballard_anthropic.tsv', 'record/positions.tsv', 'record/chip_clients.tsv',
                'record/issue_terms.tsv', 'record/firm_reports.tsv', 'record/firm_side.tsv', 'record/two_lists.tsv', 'quotes.tsv']
CARD_FILES = ['elements.tsv', 'figure_1.html', 'figure_2.html', 'figure_3.html']
PRONOUN = re.compile(r'\b(he|she|him|her|his|hers|himself|herself|they|them|their|theirs|themselves)\b', re.I)
VERB = re.compile(r'\b(lobbied|lobbies|worked|works (?:for|at|with|in)|return(?:ed|s|ing)? to|went back to|met with|pitched|advised|briefed|contacted|contacts)\b', re.I)
NSA_OUT = re.compile(r'National Security (?:Advisor|Agency)', re.I)
RANK = re.compile(r'\b(?:former|ex-)\s*(?:deputy|DNI|CIA|spy|intelligence|NSC|White House|official|officer|aide|adviser|advisor)\b|\bspy\b|\bDDNI\b|\bdeputy DNI\b|deputy director of national intelligence|\bspymaster\b', re.I)
THIRTEEN = re.compile(r'\b(?:13|thirteen)\b(?! clients)', re.I)  # a count of 13 people; "13 clients" is the firm's side
COUNCIL = re.compile(r'(?<!Security )\bcouncil\b', re.I)
NUMBER = re.compile(r'\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven)\b', re.I)
DATEWORDS = re.compile(r'March 4|March 9|April 10|\bletter\b|registration|effective|\bhired?\b', re.I)
SEQUENCE = re.compile(r'\b(?:after|afterward|following|in response|response to|in the wake|later|soon|shortly|because|prompted|triggered|then)\b', re.I)
MONEYWORDS = re.compile(r'LD-203|contribution|donat|\bgave\b|\bhonoree', re.I)
DOLLAR = re.compile(r'\$[0-9][0-9,]*(?:\.[0-9]{2})?')
PRESS = re.compile(r'\bICIJ\b|\bpress\b|Washington Post|Bloomberg|\bNPR\b|reported', re.I)
NAMED_OUT = re.compile(r'CHADWICK|BLALOCK', re.I)
BASE68 = ('one per registrant and quarter', 'the amended one where there is one')
QUOTED = re.compile(r'"([^"]+)"')


def tsv(p):
    return M.tsv(p)


def sentences(s):
    return [x for x in re.split(r'(?<=[.!?])\s+|\n+', s) if x.strip()]


def allowed_dollars():
    return {b['income_as_filed'] for b in tsv(F / 'record' / 'ballard_anthropic.tsv') if b['income_as_filed']}


def quote_found(q, Q):
    return any(M.pieces_in_order(q, x['quotation']) for x in Q)


def rules(s, where, Q, required, kind='card'):
    """The conditions over one card's drawn words (all its texts, one per line) or one text. Returns [(condition, message)]."""
    X = []
    body = s
    for r in required:
        body = body.replace(r, ' ')
    own = [x['quotation'] for x in Q if x['kind'] == 'firm']  # the firm's own words, quoted as its own and found in its saved page
    nsa_body = QUOTED.sub(lambda m: ' ' if m.group(1) in own else m.group(0), body)
    dollars = allowed_dollars()
    dol_variants = dollars | {d[:-3] for d in dollars}
    if NSA_OUT.search(nsa_body):
        X.append(('b', f'{where}: "NSA" spelled out in the card\'s own voice'))
    for sen in sentences(body):
        if VERB.search(sen):
            X.append(('g', f'{where}: a verb that ties a person to an agency: {VERB.search(sen).group(0)!r}'))
        if RANK.search(sen):
            X.append(('e', f'{where}: a post reworded into an office or a rank: {RANK.search(sen).group(0)!r}'))
        if THIRTEEN.search(sen) and not ('of 49' in sen and 'another list' in sen):
            X.append(('a', f'{where}: a count of 13 without its rule, base and other-list line'))
        if COUNCIL.search(sen) and NUMBER.search(sen):
            X.append(('d', f'{where}: council members counted: {sen[:80]!r}'))
        if DATEWORDS.search(sen) and SEQUENCE.search(sen):
            X.append(('i', f'{where}: a word of sequence or cause beside the dates: {SEQUENCE.search(sen).group(0)!r}'))
        if MONEYWORDS.search(sen):
            X.append(('k', f'{where}: LD-203 money: {MONEYWORDS.search(sen).group(0)!r}'))
        for d in DOLLAR.findall(sen):
            if d not in dol_variants:
                X.append(('k', f'{where}: a dollar figure that is not an income as filed: {d}'))
        if PRONOUN.search(sen):
            X.append(('l', f'{where}: a pronoun: {PRONOUN.search(sen).group(0)!r}'))
        if NAMED_OUT.search(sen):
            X.append(('c', f'{where}: a lobbyist who gets no card: {NAMED_OUT.search(sen).group(0)!r}'))
    for m in QUOTED.finditer(body):
        q = m.group(1)
        if not quote_found(q, Q):
            X.append(('e', f'{where}: a quotation not found in quotes.tsv: {q[:70]!r}'))
        n = len([w for w in q.replace('...', ' ').split()])
        if PRESS.search(body[max(0, m.start() - 160):m.start()]) and n > 14:
            X.append(('j', f'{where}: a news quotation of {n} words'))
    if re.search(r'\b68\b', body) and not all(b in body for b in BASE68):
        X.append(('h', f'{where}: "of 68" without its base'))
    if kind == 'card':
        for r in required:
            if r not in s:
                X.append(('f', f'{where}: a sentence of (f) is missing: {r[:40]!r}'))
    return X


def card_text(els, n):
    return '\n'.join(e['text'] for e in els if e['element_id'].startswith(f'{n}.') and e['kind'] != 'mark')


def card_faults(els, Q, required):
    X = []
    for n in (1, 2, 3):
        X += rules(card_text(els, n), f'card {n}', Q, required)
    for n, w in ((1, 'Official dates of service: not found.'), (2, 'Official dates of service: not found.')):
        if w not in card_text(els, n):
            X.append(('l', f'card {n}: "{w}" is missing'))
    t3 = card_text(els, 3)
    for name, words in (('SUPERMICRO', 'export control'), ('ADVANCED MICRO DEVICES', 'license applications')):
        if name not in t3 or words not in t3:
            X.append(('j', f'card 3: the chip client {name} with "{words}" is missing'))
    return X


def record_faults(els):
    """Every drawn element against its record row (test 3)."""
    X = []
    E = {e['element_id']: e for e in els}
    R = {r['id']: r for r in tsv(F / 'record.tsv')}
    B = tsv(F / 'record' / 'ballard_anthropic.tsv')
    P = tsv(F / 'record' / 'positions.tsv')
    C = tsv(F / 'record' / 'chip_clients.tsv')
    fox = [p for p in P if p['lobbyist_id'] == '155100'][0]
    ket = [p for p in P if p['lobbyist_id'] == '152173']
    for eid, p in (('1.filed', fox), ('2.filed', ket[0])):
        if E[eid]['text'] != '"' + p['drawn_cut'] + '"':
            X.append(('e', f'{eid}: the filed words are not record/positions.tsv drawn_cut'))
        for q in ([p] if eid == '1.filed' else ket):
            if not M.pieces_in_order(E[eid]['text'].strip('"'), q['covered_position_as_filed']):
                X.append(('e', f'{eid}: the filed words are not, piece by piece, the wording on filing {q["filing_uuid"][:8]}'))
    b3 = [b for b in B if b['filing_uuid'] == R['A.odni_filing']['value']][0]
    if E['1.odni']['text'].strip('"') not in b3['houses_and_agencies_listed'].split(' | '):
        X.append(('e', '1.odni: not a house or agency the report lists'))
    rest = [e for e in b3['houses_and_agencies_listed'].split(' | ') if e != M.ODNI]
    if E['1.also']['text'] != 'With: ' + '; '.join(rest) + '.':
        X.append(('e', '1.also: not the other houses and agencies the report lists'))
    if E['1.one']['text'] != f'{R["A.reports_odni"]["value"]} of {R["A.reports"]["value"]}':
        X.append(('h', '1.one: not record.tsv A.reports_odni of A.reports'))
    if f'only report of {R["A.reports"]["value"]}' not in E['1.one.t']['text'] or 'ten registrants' not in E['1.one.t']['text'] or R['A.registrants']['value'] != '10':
        X.append(('h', '1.one.t: the base is not record.tsv A.reports and A.registrants'))
    reps = [b for b in B if b['filing_type'] != 'RR']
    rows = [e['text'] for k, e in E.items() if re.match(r'2\.e[0-9]+$', k)]
    drawn = {(e['element_id'].split('.')[1], e['element_id'].split('.')[2]) for e in els if re.match(r'2\.e[0-9]+\.q[0-9]$', e['element_id'])}
    want = {(f'e{j + 1}', f'q{i + 1}') for j, ent in enumerate(rows) for i, b in enumerate(reps) if ent in b['houses_and_agencies_listed'].split(' | ')}
    if drawn != want:
        X.append(('e', f'card 2: marks {sorted(drawn ^ want)} differ from record/ballard_anthropic.tsv'))
    for i, b in enumerate(B, 1):
        if E[f'3.r{i}.i']['text'] != '"' + b['issue_words_as_filed'] + '"':
            X.append(('e', f'3.r{i}.i: not the issue words as filed'))
        if E[f'3.r{i}.m']['text'] != (b['income_as_filed'] or 'none filed'):
            X.append(('k', f'3.r{i}.m: not the income as filed'))
        if E[f'3.r{i}.a']['text'] != ('; '.join(b['houses_and_agencies_listed'].split(' | ')) or 'none filed'):
            X.append(('e', f'3.r{i}.a: not the houses and agencies listed'))
    names = [E[k]['text'] for k in E if re.match(r'3\.c[0-9]+\.name$', k)]
    if names != list(dict.fromkeys(c['client_as_filed'] for c in C)):
        X.append(('j', f'card 3: chip clients drawn {names} are not record/chip_clients.tsv'))
    for k in E:
        m = re.match(r'3\.c([0-9]+)\.w$', k)
        if m:
            cl = E[f'3.c{m.group(1)}.name']['text']
            whole = [c['issue_words_as_filed'] for c in C if c['client_as_filed'] == cl]
            if not whole or not E[k]['text'] or not M.pieces_in_order(E[k]['text'].strip('"'), whole[0]):
                X.append(('e', f'{k}: the issue words are not, piece by piece, as filed'))
    return X


def lda_quotes_faults(Q):
    X = []
    S = {r['source_id']: r for r in tsv(F / 'sources.tsv')}
    for q in Q:
        if q['source_id'] in S and S[q['source_id']]['in_this_folder'].startswith('record/'):
            raw = (F / S[q['source_id']]['in_this_folder']).read_text(encoding='utf-8')
            vals = set()
            def walk(o):
                if isinstance(o, dict):
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
                elif isinstance(o, str):
                    vals.add(o)
            walk(json.loads(raw))
            if q['quotation'] not in vals:
                X.append(('e', f'quotes.tsv {q["quote_id"]}: not found character for character in {q["source_id"]}'))
    return X


# ---------------------------------------------------------------- emphasis: size, order and red rest on a record row
def group_key(eid):
    return re.sub(r'[0-9]+', '#', eid.split('.', 1)[1]) if '.' in eid else eid


def emphasis_faults(els):
    """One size in every repeated group of elements (the rows and marks of card 2's grid, the rows of card 3); the rows of card 2 in the
    order first listed, then as the report prints them; card 3's box in the order of record/issue_terms.tsv; every red word with a basis
    that holds: the same words on both sides (a filed post and a house or agency the same report lists), a line of the same card that
    says what the red marks, or a count that is the value of record.tsv."""
    X = []
    E = {e['element_id']: e for e in els}
    groups = {}
    for e in els:
        k = (e['element_id'].split('.')[0], group_key(e['element_id']))
        if '#' in k[1]:
            groups.setdefault(k, set()).add(e['size_px_on_1500'])
    for (n, k), sizes in sorted(groups.items()):
        if len(sizes) > 1:
            X.append(('g', f'card {n}: the repeated elements {k} are drawn at {len(sizes)} sizes, and no record row sets one apart'))
    B = tsv(F / 'record' / 'ballard_anthropic.tsv')
    want = []
    for b in [b for b in B if b['filing_type'] != 'RR']:
        for x in b['houses_and_agencies_listed'].split(' | '):
            if x not in want:
                want.append(x)
    got = [E[k]['text'] for k in sorted((k for k in E if re.fullmatch(r'2\.e[0-9]+', k)), key=lambda k: int(k[3:]))]
    if got != want:
        X.append(('g', 'card 2: the rows are not in the order first listed, then as the report prints them'))
    if 'first listed, then in the order the report prints' not in card_text(els, 2):
        X.append(('g', 'card 2: the order of the rows is not stated on the card'))
    I = [r['client_as_filed'] for r in tsv(F / 'record' / 'issue_terms.tsv')]
    got3 = [E[k]['text'] for k in sorted((k for k in E if re.fullmatch(r'3\.c[0-9]+\.name', k)), key=lambda k: int(k.split('.')[1][1:]))]
    if got3 and got3 != I:
        X.append(('g', "card 3: the box's rows are not in the order of record/issue_terms.tsv"))
    R = {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    for e in els:
        reds = [w for w in e['red_words'].split(' | ') if w]
        if not reds:
            continue
        n = e['element_id'].split('.')[0]
        b = e.get('red_basis', '')
        m2 = re.match(r'both sides: ([0-9.a-z]+) .*?/ ([0-9.a-z]+) ', b + ' ')
        m3 = re.match(r'said in words: ([0-9.a-z]+) ', b + ' ')
        m4 = re.match(r'a count: record\.tsv (\S+) of (\S+)$', b)
        ok = False
        if m2 and m2.group(1) in E and m2.group(2) in E and e['element_id'] in (m2.group(1), m2.group(2)):
            a, c = E[m2.group(1)], E[m2.group(2)]
            ok = (a['element_id'].split('.')[0] == c['element_id'].split('.')[0] == n and a['kind'] == 'filed' and c['kind'] == 'listed'
                  and all(w in a['text'] and w in c['text'] and w in a['red_words'].split(' | ') and w in c['red_words'].split(' | ') for w in reds))
        elif m3 and m3.group(1) in E:
            k = E[m3.group(1)]
            ok = k['element_id'].split('.')[0] == n and k['text'].startswith('In red:') and all(w in k['text'] for w in reds)
        elif m4:
            ok = reds == [e['text']] and e['text'] == f'{R.get(m4.group(1))} of {R.get(m4.group(2))}'
        if not ok:
            X.append(('r', f'{e["element_id"]}: red words without the same words on both sides, a line that says what they mark, or a record count'))
    return X


# ---------------------------------------------------------------- the firm's side of each count (condition m), recounted from the 47 pages
BODY = {'WHO': 'White House Office', 'EOP': 'Executive Office of the President (EOP)', 'NSC': 'Natl Security Council (NSC)',
        'ODNI': 'Director of National Intelligence (ODNI)', 'DOD': 'Defense, Dept of (DOD)'}
WHO_IS = {'AMARYLLIS FOX KENNEDY': 155100, 'MICAH KETCHEL': 152173}


def recount():
    """Counted here again, by this script's own reading of record/lda/BP-2026-*.json (not by build/make_record.py)."""
    S = [r for r in tsv(F / 'sources.tsv') if r['source_id'].startswith('BP-2026-')]
    allf = []
    for r in S:
        allf += json.loads((F / r['in_this_folder']).read_text(encoding='utf-8'))['results']
    rep = {}
    for r in sorted(allf, key=lambda r: (r['dt_posted'], r['filing_uuid'])):
        t = r['filing_type']
        if t in ('RR', 'RA'):
            continue
        k = (r['client']['id'], r['filing_period'])
        if k not in rep or t.endswith('A') or not rep[k]['filing_type'].endswith('A'):
            rep[k] = r
    reps = list(rep.values())

    def ents(r):
        return {g['name'] for a in r['lobbying_activities'] for g in a['government_entities']}

    def names(r, lid):
        return any(l['lobbyist']['id'] == lid for a in r['lobbying_activities'] for l in a['lobbyists'])
    out = {'F.filings': len(allf), 'F.client_names': len({r['client']['name'] for r in allf}), 'F.reports': len(reps),
           'F.reports_none_listed': sum(1 for r in reps if not ents(r))}
    for k, b in BODY.items():
        out[f'F.reports_{k}'] = sum(1 for r in reps if b in ents(r))
        out[f'F.clients_{k}'] = len({r['client']['id'] for r in reps if b in ents(r)})
    anth = [r for r in reps if r['client']['name'].startswith('ANTHROPIC')]
    oth = [r for r in reps if BODY['ODNI'] in ents(r) and r not in anth]
    out['F.odni_other_clients'] = len({r['client']['id'] for r in oth})
    if out['F.odni_other_clients'] == 1:
        out['F.odni_other_client'] = oth[0]['client']['name']
    out['F.odni_other_name_fox'] = sum(1 for r in oth if names(r, WHO_IS['AMARYLLIS FOX KENNEDY']))
    side = {}
    for nm, lid in WHO_IS.items():
        key = 'FOX' if lid == 155100 else 'KETCHEL'
        fl = [r for r in allf if names(r, lid)]
        out[f'F.{key}.filings'] = len(fl)
        out[f'F.{key}.clients'] = len({r['client']['id'] for r in fl})
        out[f'F.{key}.reports'] = sum(1 for r in reps if names(r, lid))
        for k, b in BODY.items():
            a = [r for r in reps if names(r, lid)]
            o = [r for r in reps if not names(r, lid)]
            side[(nm, b)] = (sum(b in ents(r) for r in a), len(a), sum(b in ents(r) for r in o), len(o))
    terms = [t['term'].lower() for t in tsv(HERE / 'issue_terms.tsv')]
    hit = {}
    for r in allf:
        for a in r['lobbying_activities']:
            got = {t for t in terms if t in (a['description'] or '').lower()}
            if got:
                hit.setdefault(r['client']['name'], set()).update(got)
    out['F.term_clients'] = len(hit)
    order = sorted(hit, key=lambda c: (-len(hit[c]), c))
    return out, side, order


def firm_faults(els, R=None, side_rows=None, limits=None):
    X = []
    out, side, order = recount()
    R = R if R is not None else {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    side_rows = side_rows if side_rows is not None else tsv(F / 'record' / 'firm_side.tsv')
    for k, v in out.items():
        if R.get(k) != str(v):
            X.append(('m', f'record.tsv {k}: {R.get(k)}, recounted {v}'))
    for r in side_rows:
        want = side[(r['lobbyist'], r['house_or_agency'])]
        if tuple(int(r[c]) for c in ('reports_naming_the_lobbyist_that_list_it', 'reports_naming_the_lobbyist', 'other_reports_that_list_it', 'other_reports')) != want:
            X.append(('m', f'record/firm_side.tsv {r["lobbyist"]}, {r["house_or_agency"]}: not the recount {want}'))
    if [r['client_as_filed'] for r in tsv(F / 'record' / 'issue_terms.tsv')] != order:
        X.append(('m', 'record/issue_terms.tsv: not the clients the fixed terms pick, in their order'))
    E = {e['element_id']: e['text'] for e in els}
    w = side[('MICAH KETCHEL', BODY['WHO'])]
    need = {'1.firm': [f"for one other client, {R.get('F.odni_other_client')}," if out['F.odni_other_clients'] == 1 else '\x00',
                       'on reports that do not name this lobbyist' if out['F.odni_other_name_fox'] == 0 else '\x00',
                       f"on {out['F.FOX.filings']} of its {out['F.filings']:,} filings of 2026, for {out['F.FOX.clients']} clients."],
            '2.firm': [f"of its {out['F.reports']:,} reports of 2026 (one per client and quarter)",
                       f'the White House Office is on {w[0]} of the {w[1]} that name this lobbyist and on {w[2]} of the {w[3]} that do not.',
                       f"for {out['F.KETCHEL.clients']} clients."],
            '3.c.lab': [f"{out['F.term_clients']} OF ITS {out['F.client_names']} CLIENT NAMES"],
            '3.c.rule': [f"run over all {out['F.filings']:,} of the firm's 2026 filings"]}
    for k, parts in need.items():
        for p in parts:
            if k not in E or p not in E[k]:
                X.append(('m', f'{k}: a figure of the firm\'s side differs from the recount'))
                break
    if limits is None:
        limits = (F / 'LIMITS.md').read_text(encoding='utf-8') if (F / 'LIMITS.md').exists() else None
    if limits is not None:
        want = {(nm, b): f'| {nm} | {b} | {a} of {n1} | {o} of {n2} | {a + o} of {n1 + n2} |' for (nm, b), (a, n1, o, n2) in side.items()}
        seen = set()
        for line in limits.splitlines():
            cells = [c.strip() for c in line.split('|')]
            if len(cells) > 3 and (cells[1], cells[2]) in want:
                seen.add((cells[1], cells[2]))
                if not line.startswith(want[(cells[1], cells[2])]):
                    X.append(('m', f'LIMITS.md: a row of a table for {cells[1]}, {cells[2]} is not the recount'))
        if seen != set(want):
            X.append(('m', 'LIMITS.md: a row of the firm\'s side is missing from its tables'))
    return X


# ---------------------------------------------------------------- claims.tsv: each sentence rests on the rows that hold its facts, and no other
MONTH_RX = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December) ([0-9]{1,2})\b(?:, ([0-9]{4}))?')
MON = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], 1)}
FILED_WORDS = ('termination',)  # a filing type the register prints, said in a sentence in words
CAPS = re.compile(r"\b[A-Z][A-Z&'-]+(?:\.|\b)(?:,? [A-Z][A-Z&'-]+(?:\.|\b))*")


def claim_facts(sen):
    F_ = [('quote', q) for q in QUOTED.findall(sen)]
    body = QUOTED.sub(' ', sen)
    for m in MONTH_RX.finditer(body):
        F_.append(('date', (MON[m.group(1)], int(m.group(2)), m.group(3))))
    body = MONTH_RX.sub(' ', body)
    for m in CAPS.finditer(body):
        t = m.group(0).rstrip('.')
        if len(t.replace(' ', '').replace(',', '')) >= 5:
            F_.append(('name', t))
    body = CAPS.sub(' ', body)
    for w in FILED_WORDS:
        if re.search(rf'\b{w}\b', body, re.I):
            F_.append(('word', w))
    for n in re.findall(r'(?<![\w.])[0-9][0-9,]*(?:\.[0-9]+)?', body):
        F_.append(('number', n.replace(',', '').rstrip('.')))
    return F_


def nosha(r):
    """A row's text without its read_from_sha256 cell: the digits of a sha256 are no fact of a sentence."""
    return '\t'.join(v for k, v in r.items() if k != 'read_from_sha256')


def claim_rows():
    """Every row a sentence may rest on: id -> (text it holds, the quotation alone for quotes.tsv rows)."""
    T = {}
    for q in tsv(F / 'quotes.tsv'):
        T['quotes.tsv ' + q['quote_id'].strip()] = (q['quotation'] + ' ' + q['place_in_the_source'], q['quotation'])
    for r in tsv(F / 'record.tsv'):
        T['record.tsv ' + r['id']] = (r['value'] + ' ' + r['what'], None)
    for r in tsv(F / 'record' / 'firm_side.tsv'):
        T[f'record/firm_side.tsv {r["lobbyist"]}, {r["house_or_agency"]}'] = (nosha(r), None)
    for r in tsv(F / 'record' / 'ballard_anthropic.tsv'):
        T[f'record/ballard_anthropic.tsv {r["filing_uuid"][:8]}'] = (nosha(r), None)
    for r in tsv(F / 'record' / 'issue_terms.tsv'):
        T[f'record/issue_terms.tsv {r["client_as_filed"]}'] = (nosha(r), None)
    for r in tsv(F / 'record' / 'chip_clients.tsv'):
        T.setdefault(f'record/chip_clients.tsv {r["filing_uuid"][:8]}', (nosha(r), None))
    return T


def holds(row, fact):
    text, quotation = row
    k, v = fact
    if k == 'quote':
        return M.pieces_in_order(v, quotation if quotation is not None else text)
    if k == 'date':
        mo, d, y = v
        iso = f'-{mo:02d}-{d:02d}'
        return (iso in text and (y is None or (y + iso) in text)) or (f'{list(MON)[mo - 1]} {d}' in text and (y is None or y in text))
    if k == 'word':
        return re.search(rf'\b{v}\b', text, re.I) is not None
    if k == 'number':
        return re.search(rf'(?<![0-9.]){re.escape(v)}(?![0-9])', re.sub(r'(?<=[0-9]),(?=[0-9]{3})', '', text)) is not None
    return v in text


PRIORITY = {'quote': ('quotes.tsv',), 'name': ('quotes.tsv', 'record/issue_terms.tsv', 'record.tsv', 'record/firm_side.tsv'),
            'date': ('record.tsv', 'record/ballard_anthropic.tsv', 'quotes.tsv'),
            'number': ('record.tsv', 'record/firm_side.tsv', 'record/issue_terms.tsv', 'record/ballard_anthropic.tsv', 'quotes.tsv'),
            'word': ('record/chip_clients.tsv', 'record/ballard_anthropic.tsv')}


def rests_on(sen, T=None):
    """The rows a sentence rests on: for each of its facts in turn, a row already named that holds it, or else the first row that
    holds it (quotations from quotes.tsv; dates and counts from record.tsv first). '?' marks a fact no row holds."""
    T = T or claim_rows()
    out = []
    facts = claim_facts(sen)
    for f in facts:
        if any(holds(T[r], f) for r in out):
            continue
        c = [(-sum(holds(T[r], g) for g in facts), i, r) for i, pre in enumerate(PRIORITY[f[0]]) for r in T if r.startswith(pre + ' ') and holds(T[r], f)]
        out.append(min(c)[2] if c else '?' + f[0])
    return out


def claims_faults(rows):
    T = claim_rows()
    X = []
    for r in rows:
        ids = [x.strip() for x in r['rests_on'].split(';') if x.strip() and x.strip() != '-']
        facts = claim_facts(r['sentence'])
        bad = [x for x in ids if x not in T]
        if bad:
            X.append(('claims', f'claims.tsv {r["n"]}: rests on rows that do not exist: {bad}'))
            continue
        miss = [f for f in facts if not any(holds(T[x], f) for x in ids)]
        idle = [x for x in ids if not any(holds(T[x], f) for f in facts)]
        if miss:
            X.append(('claims', f'claims.tsv {r["n"]}: {len(miss)} fact(s) on no row it rests on'))
        if idle:
            X.append(('claims', f'claims.tsv {r["n"]}: rests on rows that hold none of its facts: {idle}'))
        if not facts:
            X.append(('claims', f'claims.tsv {r["n"]}: no fact to rest on'))
    return X


# Pages not copied here (Anthropic's page, the ICIJ article): the entry holds no saved copy of them, only the words drawn.
OUTSIDE = 14  # the most words of one outside page in all files of the entry and the texts handed with it, together
RUN = 7  # a run of this many words or more in a row shared with a page counts as words of the page
SHORT = 4  # shared runs of SHORT to RUN - 1 words, outside a marked quotation, are printed for the eye and not counted
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
URL = re.compile(r'https?://\S+')
QUOTED = re.compile(r'"([^"\n]{3,})"')
GAP = '0rn0'  # stands for each word of a register name: it matches nothing, so a register name breaks a run


def page_text(raw):
    import html
    s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('​', '')
    return re.sub(r'\s+', ' ', t)


def found_in_order(q, t):
    at = 0
    for piece in [x.strip() for x in q.split('...') if x.strip()]:
        i = t.find(piece, at)
        if i < 0:
            return False
        at = i + len(piece)
    return True


def entry_texts(texts=''):
    """Every file of the entry that reads as text (the pictures and fonts do not), and every file of the folder of texts handed with
    the entry (--texts), with addresses left out: an address is the source's name, not words of its page."""
    T = {}
    for root, pre in ((F, ''), (Path(texts), 'texts/') if texts else (None, None)):
        if root is None:
            continue
        for f in sorted(root.rglob('*')):
            if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.png', '.otf', '.ttf', '.woff', '.woff2'):
                try:
                    T[pre + str(f.relative_to(root))] = URL.sub(' ', f.read_text(encoding='utf-8'))
                except UnicodeDecodeError:
                    pass
    return T


def register_names():
    """The names of the houses and agencies as the saved filings of the entry print them (government_entities): such a name, standing
    in a page and in the entry, is the register's name, not words taken from the page."""
    N = set()

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get('government_entities'), list):
                for g in o['government_entities']:
                    if isinstance(g, dict) and g.get('name'):
                        N.add(g['name'])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in sorted((F / 'record' / 'lda').glob('*.json')):
        walk(json.loads(f.read_text(encoding='utf-8')))
    # the same name as the filing prints it, without the letters in brackets at its end ("Director of National Intelligence")
    N |= {re.sub(r'\s*\([A-Z]+\)$', '', n) for n in N if len(re.sub(r'\s*\([A-Z]+\)$', '', n).split()) >= 2}
    return sorted(N, key=len, reverse=True)


REGISTER = None


def plain(text):
    return WORD.findall(text.lower())


WORDS = {}


def words(text):
    """The words of a text, each word of a register name replaced by GAP (one for one, so the positions stay those of plain()).
    Kept for each text once read (the count reads the same files for every page)."""
    global REGISTER
    if text not in WORDS:
        if REGISTER is None:
            REGISTER = re.compile('|'.join(re.escape(n) for n in register_names()), re.I)
        WORDS[text] = WORD.findall(REGISTER.sub(lambda m: (' ' + GAP + ' ') * len(plain(m.group(0))), text).lower())
    return WORDS[text]


GOV = None
GOV_DONE = {}


def gov_grams(grams):
    """Of the given runs of RUN words, those that stand whole in a text of the register the entry holds (record/lda/): such a run is
    the register's, not the page's."""
    global GOV
    key = frozenset(grams)
    if key in GOV_DONE:
        return GOV_DONE[key]
    if GOV is None:
        GOV = [words(f.read_text(encoding='utf-8')) for f in sorted((F / 'record' / 'lda').glob('*.json'))]
    out = set()
    for w in GOV:
        for j in range(len(w) - RUN + 1):
            g = tuple(w[j:j + RUN])
            if g in grams:
                out.add(g)
    GOV_DONE[key] = out
    return out


REG_TEXT = None


def in_register(q):
    """A quoted passage that stands, piece by piece, in a saved filing of the entry is the register's words, not the page's."""
    global REG_TEXT
    if REG_TEXT is None:
        REG_TEXT = ' '.join(' '.join(plain(f.read_text(encoding='utf-8'))) for f in sorted((F / 'record' / 'lda').glob('*.json')))
    return all((' ' + ' '.join(plain(x)) + ' ') in (' ' + REG_TEXT + ' ') for x in q.split('...') if plain(x))


def find_seq(seq, w):
    n = len(seq)
    return [i for i in range(len(w) - n + 1) if w[i:i + n] == seq] if n else []


def marked_positions(t, qs, T):
    """The positions of the page's words that a file marks as taken from it: each quotation of quotes.tsv of this page, and every
    passage in double quotation marks in a file of the entry or the texts that is found, piece by piece, in the page. Every word counts,
    whatever its length; a passage found at more than one place of the page counts once (its first place)."""
    pw = plain(t)
    pos, which = set(), []
    marked = [q['quotation'] for q in qs]
    for name, text in T.items():
        for m in QUOTED.finditer(text):
            if found_in_order(m.group(1).strip(), t) and len(plain(m.group(1))) >= 2 and not in_register(m.group(1).strip()):
                marked.append(m.group(1).strip())
    for q in dict.fromkeys(marked):
        for piece in [x.strip() for x in q.split('...') if x.strip()]:
            hit = find_seq(plain(piece), pw)
            if hit:
                pos.update(range(hit[0], hit[0] + len(plain(piece))))
                which.append(piece)
    return pos, which


def page_words_used(page_words, T, n=RUN):
    """The positions of the page's words that stand in some file as part of a run of n or more words in a row; a run that holds a
    register name, or that stands whole in a register text the entry holds, does not count. The saved filings themselves
    (record/lda/) are register texts: a run read there is the register's, so they are not searched for runs."""
    grams = {}
    for i in range(len(page_words) - n + 1):
        g = tuple(page_words[i:i + n])
        if GAP not in g:
            grams.setdefault(g, []).append(i)
    if n == RUN:
        for g in gov_grams(grams):
            del grams[g]
    used, where, runs = set(), {}, {}
    for name, text in T.items():
        if name.startswith('record/lda/'):
            continue
        w = words(text)
        hits = set()
        for j in range(len(w) - n + 1):
            for i in grams.get(tuple(w[j:j + n]), ()):
                used.update(range(i, i + n))
                where.setdefault(name, set()).update(range(i, i + n))
                hits.add((j, i))
        for j, i in hits:  # each shared run as it stands in this file: its first match, then as far as the matches go on together
            if (j - 1, i - 1) not in hits:
                k = 1
                while (j + k, i + k) in hits:
                    k += 1
                runs.setdefault((i, k + n - 1), set()).add(name)
    page_words_used.runs = runs
    return used, where


def page_count(t, qs, T):
    """The count of the words of one page: the words marked as taken from it, and the words of every other run of RUN or more shared with
    it, each passage once. Returns (count, marked positions, run positions, files, shorter runs for the eye)."""
    mk, _ = marked_positions(t, qs, T)
    pw = words(t)
    used, where = page_words_used(pw, T)
    page_words_used(pw, T, SHORT)
    pl = plain(t)
    shorter = {}
    for (i, k), files in sorted(page_words_used.runs.items()):
        if not set(range(i, i + k)) <= (used | mk):  # a run inside a counted passage is already counted
            shorter.setdefault(' '.join(pl[i:i + k]), set()).update(files)
    shorter = [(w, sorted(f)) for w, f in shorter.items()]
    return len(mk | used), mk, used, sorted(where), shorter


def pages_not_here():
    return [r for r in tsv(F / 'sources.tsv') if r['in_this_folder'] == 'not copied here']


def saved_copies(folder):
    import hashlib
    H = {}
    for f in sorted(Path(folder).rglob('*')):
        if f.is_file():
            H.setdefault(hashlib.sha256(f.read_bytes()).hexdigest(), f)
    return H


def outside_faults(rows, texts_of_pages, Q, T, show=False):
    """rows: sources.tsv rows not copied here; texts_of_pages: source_id -> page text. Returns (faults, lines)."""
    X, L = [], []
    for r in rows:
        t = texts_of_pages[r['source_id']]
        qs = [q for q in Q if q['source_id'] == r['source_id']]
        nf = [q['quote_id'] for q in qs if not found_in_order(q['quotation'], t)]
        X += [('e', f'quotes.tsv {x}: not found in the saved copy of {r["source_id"]}') for x in nf]
        outside = 'at most 14' in r['kind_of_page']
        n, mk, used, where, shorter = page_count(t, qs, T)
        L.append(f'{r["source_id"]} ({r["kind_of_page"].split(":")[0]}): {len(qs) - len(nf)} of {len(qs)} quotations found in the saved copy; '
                 f'{n} of its words counted ({len(mk)} in quotations marked as taken from it, {len(used - mk)} more in runs of {RUN} or more)'
                 + (f' (at most {OUTSIDE})' if outside else ' (the client\'s own statement: not held to 14)')
                 + (f'; runs of {RUN} or more in {", ".join(where)}' if where else f'; no run of {RUN} or more in any file'))
        if show:
            L += [f'    shorter shared run, not counted: [{w}] ({", ".join(f[:4])}{f" and {len(f) - 4} more files" if len(f) > 4 else ""})' for w, f in shorter]
            if not shorter:
                L.append(f'    shorter shared runs of {SHORT} to {RUN - 1} words: none')
        if outside and n > OUTSIDE:
            X.append(('j', f'{r["source_id"]}: {n} words of an outside page in the files (at most {OUTSIDE})'))
    return X, L


def copy_faults(rows):
    """No saved copy of a page that is not copied here stands in the entry (by sha256), and no file of the entry is a web page."""
    import hashlib
    X = []
    shas = {r['sha256_of_the_saved_copy_read'] for r in rows}
    for f in sorted(F.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts:
            if hashlib.sha256(f.read_bytes()).hexdigest() in shas:
                X.append(('j', f'{f.relative_to(F)}: a saved copy of a page that is not to be copied here'))
            elif f.suffix in ('.htm', '.html') and not re.fullmatch(r'figure_[0-9]\.html', f.name):
                X.append(('j', f'{f.relative_to(F)}: a web page in the entry'))
    return X


MANIFESTS = ('MANIFEST.sha256', 'MANIFEST.tsv')


def manifest_faults(texts=None):
    """Each manifest lists every file of the entry but the two manifests, by its sha256; neither lists the other (nor itself).
    texts: manifest name -> its text (default: the files)."""
    X = []
    files = {str(f.relative_to(F)) for f in F.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name not in MANIFESTS}
    import hashlib
    for m in MANIFESTS:
        t = texts[m] if texts is not None else ((F / m).read_text(encoding='utf-8') if (F / m).exists() else None)
        if t is None:
            X.append(('manifest', f'{m}: not in the entry'))
            continue
        if m == 'MANIFEST.tsv':
            rows = [ln.split('\t') for ln in t.rstrip('\n').split('\n')[1:]]
            listed = {r[0]: r[1] for r in rows if len(r) >= 2}
        else:
            rows = [ln.split('  ', 1) for ln in t.rstrip('\n').split('\n') if ln]
            listed = {r[1]: r[0] for r in rows if len(r) == 2}
        for x in MANIFESTS:
            if x in listed:
                X.append(('manifest', f'{m} lists {x}'))
        if set(listed) - set(MANIFESTS) != files:
            X.append(('manifest', f'{m}: does not list every file of the entry but the two manifests'))
        for path, h in listed.items():
            if path in files and hashlib.sha256((F / path).read_bytes()).hexdigest() != h:
                X.append(('manifest', f'{m}: {path} differs from its sha256'))
    return X


SHA_TABLES = ['record.tsv', 'record/reports.tsv', 'record/ballard_anthropic.tsv', 'record/positions.tsv', 'record/chip_clients.tsv',
              'record/issue_terms.tsv', 'record/firm_reports.tsv', 'record/firm_side.tsv', 'record/two_lists.tsv', 'quotes.tsv']


def sha_faults(tables=None):
    """Every row of every record table the entry makes names the files it was read from by their sha256 (column read_from_sha256):
    no empty cell, and every value the sha256 of a source in sources.tsv or of one of the roster's two tables."""
    import hashlib
    known = {r['sha256_of_the_saved_copy_read'] for r in tsv(F / 'sources.tsv')}
    known |= {hashlib.sha256((F / 'record' / f).read_bytes()).hexdigest() for f in ('roster_rows.tsv', 'roster_hits.tsv')}
    X = []
    for t in SHA_TABLES:
        rows = tables[t] if tables is not None and t in tables else tsv(F / t)
        for i, r in enumerate(rows, 2):
            v = r.get('read_from_sha256') or ''
            if not v or any(x not in known for x in v.split(' | ')):
                X.append(('sha', f'{t} line {i}: read_from_sha256 empty or not a source\'s sha256'))
    return X


PLANTS = [  # (what, condition, change to the elements)
    ('a changed word in a filed position', 'e', lambda E: E['1.filed'].update(text=E['1.filed']['text'].replace('Deputy', 'Assistant'))),
    ('a verb tying a person to an agency', 'g', lambda E: E['1.sub'].update(text=E['1.sub']['text'] + ' AMARYLLIS FOX KENNEDY lobbied the Director of National Intelligence.')),
    ('"NSA" spelled out', 'b', lambda E: E['2.filed'].update(text=E['2.filed']['text'].replace('the NSA', 'the National Security Advisor'))),
    ('a count of 13 without its base', 'a', lambda E: E['1.sub'].update(text=E['1.sub']['text'] + ' 13 of Anthropic\'s lobbyists held such a post.')),
    ('a council count', 'd', lambda E: E['2.sub'].update(text=E['2.sub']['text'] + ' Six of the 11 members of its advisory council held such a post.')),
    ('an "after" between the two dates', 'i', lambda E: E['3.d.eff'].update(text=E['3.d.eff']['text'] + ', five days after the letter')),
    ('the chip clients left off card 3', 'j', lambda E: [E[k].update(text='') for k in E if re.match(r'3\.c[0-9]+\.(name|w)$', k)]),
    ('LD-203 money', 'k', lambda E: E['3.sub'].update(text=E['3.sub']['text'] + ' Its lobbyists reported $187,750.00 in LD-203 items.')),
    ('a pronoun', 'l', lambda E: E['1.dates'].update(text=E['1.dates']['text'] + ' Her post is printed as filed.')),
    ('a 15-word press quotation (made-up words)', 'j', lambda E: E['1.press'].update(text='The press on the departure (ICIJ, May 19, 2026): "plum river lantern quietly folds seven paper boats beside the old harbor gate again tonight"')),
    ('a missing sentence of (f)', 'f', lambda E: E['2.f2'].update(text='')),
    ('"of 68" without its base', 'h', lambda E: E['1.one.t'].update(text='The only report of 68 that lists the Director of National Intelligence (ODNI).')),
    ('the dates-not-found line taken off', 'l', lambda E: E['1.dates'].update(text='')),
    ('a card line for KIRSTEN CHADWICK', 'c', lambda E: E['2.sub'].update(text=E['2.sub']['text'] + ' KIRSTEN CHADWICK is on another registrant\'s filings.')),
    ('a post reworded into a rank', 'e', lambda E: E['1.sub'].update(text=E['1.sub']['text'] + ' A former deputy DNI.')),
    ('an income changed', 'k', lambda E: E['3.r2.m'].update(text='$135,000.00')),
    ('a mark of card 2 moved', 'e', lambda E: E.__setitem__('2.e3.q1', dict(E['2.e3.q2'], element_id='2.e3.q1'))),
    ('a row of card 2 drawn larger than the others', 'g', lambda E: E['2.e2'].update(size_px_on_1500='32')),
    ('a mark of card 2 drawn larger than the others', 'g', lambda E: E['2.e1.q1'].update(size_px_on_1500='36')),
    ('the rows of card 2 in a hand-set order', 'g', lambda E: (lambda a, b: (E['2.e1'].update(text=b), E['2.e4'].update(text=a)))(E['2.e1']['text'], E['2.e4']['text'])),
    ('the stated order of card 2 taken off', 'g', lambda E: E['2.order'].update(text='')),
    ('the rows of card 3\'s box in another order', 'g', lambda E: (lambda a, b: (E['3.c1.name'].update(text=b), E['3.c2.name'].update(text=a)))(E['3.c1.name']['text'], E['3.c2.name']['text'])),
    ('a red word on one side only', 'r', lambda E: E['2.filed'].update(red_words='State Dept. | White House')),
    ('a red word with nothing said of it', 'r', lambda E: E['3.r4.a'].update(red_basis='')),
    ('the line that says what the red marks taken off', 'r', lambda E: E['3.key'].update(text='')),
    ('a changed figure of the firm\'s side on card 1', 'm', lambda E: E['1.firm'].update(text=re.sub(r'on ([0-9]+) of', lambda m: f'on {int(m.group(1)) + 1} of', E['1.firm']['text']))),
    ('a changed figure of the firm\'s side on card 2', 'm', lambda E: E['2.firm'].update(text=re.sub(r'on ([0-9]+) of the', lambda m: f'on {int(m.group(1)) + 1} of the', E['2.firm']['text'], count=1))),
    ('the base of card 3\'s box changed', 'm', lambda E: E['3.c.lab'].update(text=E['3.c.lab']['text'].replace(' OF ITS 420', ' OF ITS 410'))),
    ('the letters spelled out in the card\'s own voice beside the firm\'s words', 'b', lambda E: E['2.nsa'].update(text=E['2.nsa']['text'] + ' The letters stand for National Security Advisor.')),
]


def all_faults(els, Q, required):
    return card_faults(els, Q, required) + record_faults(els) + emphasis_faults(els) + firm_faults(els)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default='')
    ap.add_argument('--pages', default='', help='a folder holding the saved copies of the pages not copied here (found by sha256)')
    ap.add_argument('--texts', default='', help='a folder holding the texts handed with the entry: counted with the entry\'s files')
    a = ap.parse_args()
    work = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix='check_'))
    if a.work:
        work.mkdir(parents=True, exist_ok=False)
    bad = 0
    # 1. the record made again
    (work / 'rec').mkdir()
    r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'make_record.py'), '--out', str(work / 'rec')], capture_output=True, text=True)
    diff = [f for f in RECORD_FILES if not (work / 'rec' / f).exists() or (work / 'rec' / f).read_bytes() != (F / f).read_bytes()]
    print(f'record made again: {len(RECORD_FILES) - len(diff)} of {len(RECORD_FILES)} files byte for byte' + (f'; differ {diff}' if diff else ''))
    bad += len(diff) + (r.returncode != 0)
    # 2. the cards made again
    r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'build_cards.py'), '--outdir', str(work / 'cards')], capture_output=True, text=True)
    diff = [f for f in CARD_FILES if not (work / 'cards' / f).exists() or (work / 'cards' / f).read_bytes() != (F / f).read_bytes()]
    print(f'cards made again: {len(CARD_FILES) - len(diff)} of {len(CARD_FILES)} files byte for byte' + (f'; differ {diff}' if diff else ''))
    bad += len(diff) + (r.returncode != 0)
    els = tsv(F / 'elements.tsv')
    Q = tsv(F / 'quotes.tsv')
    required = [x['sentence'] for x in tsv(HERE / 'required_lines.tsv')]
    # 3. the record rows, and the quotations of the saved lda.gov pages
    X = record_faults(els)
    print(f'elements against the record: {len(els)} elements, {len(X)} faults')
    XQ = lda_quotes_faults(Q)
    nl = sum(1 for q in Q if q['kind'] == 'filing')
    print(f'quotations of the saved lda.gov pages found again character for character: {nl - len(XQ)} of {nl}')
    # 4. the conditions
    XC = card_faults(els, Q, required)
    print(f'conditions on the three cards: {len(XC)} faults')
    XE = emphasis_faults(els)
    print(f'emphasis (one size in every repeated group; the order of card 2\'s rows and of card 3\'s box as the record states; every red word '
          f'on both sides, said in words, or a record count): {len(XE)} faults')
    XM = firm_faults(els)
    out, side, order = recount()
    print(f'the firm\'s side, recounted from the {len([r for r in tsv(F / "sources.tsv") if r["source_id"].startswith("BP-2026-")])} saved pages: '
          f'{out["F.filings"]} filings, {out["F.client_names"]} client names, {out["F.reports"]} reports; {len(XM)} faults against record.tsv, '
          f'record/firm_side.tsv, record/issue_terms.tsv, the cards and LIMITS.md')
    CL = tsv(F / 'claims.tsv') if (F / 'claims.tsv').exists() else []
    XK = claims_faults(CL)
    print(f'claims.tsv: {len(CL)} sentences, each on the rows that hold its facts and on no other: {len(XK)} faults')
    XS = sha_faults()
    print(f'every row of the {len(SHA_TABLES)} record tables names the files it was read from by their sha256: {len(XS)} faults')
    XN = manifest_faults()
    print(f'the two manifests: each lists every file of the entry but the two manifests, by its sha256, and neither lists the other: {len(XN)} faults')
    for c, m in X + XQ + XC + XE + XM + XK + XS + XN:
        print('  FAULT', c, m)
    bad += len(X) + len(XQ) + len(XC) + len(XE) + len(XM) + len(XK) + len(XS) + len(XN) + (not CL)
    # 5. the pages not copied here
    rows = pages_not_here()
    XP = copy_faults(rows)
    print(f'pages not copied here: {len(rows)} ({", ".join(r["source_id"] for r in rows)}); a saved copy or a web page in the entry: {len(XP)}')
    T = entry_texts(a.texts)
    print(f'files counted for the words of each page: {len(T)} (the entry\'s text files' + (f' and the {len(T) - len(entry_texts())} texts handed with it)' if a.texts else '; no --texts folder given)'))
    TP = {}
    if a.pages:
        H = saved_copies(a.pages)
        for r in rows:
            f = H.get(r['sha256_of_the_saved_copy_read'])
            if f is None:
                XP.append(('e', f'{r["source_id"]}: no file with its sha256 in the folder given'))
            else:
                TP[r['source_id']] = page_text(f.read_text(encoding='utf-8'))
        if len(TP) == len(rows):
            X5, lines = outside_faults(rows, TP, Q, T, show=True)
            XP += X5
            for x in lines:
                print('  ' + x)
    else:
        print('  the quotations of those pages and the words of each outside page in the entry: NOT TESTED (no --pages folder given)')
    for c, m in XP:
        print('  FAULT', c, m)
    bad += len(XP)
    # planted faults
    ok = 0
    for what, cond, change in PLANTS:
        E = {e['element_id']: dict(e) for e in els}
        change(E)
        got = all_faults(list(E.values()), Q, required)
        mine = [m for c, m in got if c == cond]
        ok += bool(mine)
        print(f'  {"refused" if mine else "NOT REFUSED"}: {what} (condition {cond})')  # the kind of plant only, never the planted words
    if TP:
        out = [r for r in rows if 'at most 14' in r['kind_of_page']]
        for r in out:
            w = TP[r['source_id']].split(' ')
            k = max(range(len(w) - 15), key=lambda i: sum(x.isalpha() for x in w[i:i + 15]))
            T2 = dict(T)
            T2['LIMITS.md'] = T2.get('LIMITS.md', '') + '\n' + ' '.join(w[k:k + 15]) + '\n'
            got = outside_faults(out, TP, Q, T2)[0]
            mine = [m for c, m in got if c == 'j']
            ok += bool(mine)
            print(f'  {"refused" if mine else "NOT REFUSED"}: a 15-word run of {r["source_id"]} put into a copy of LIMITS.md (condition j)')
            Q2 = [dict(q, quotation=re.sub(r'[A-Za-z]{4,}', 'Zebra', q['quotation'], count=1)) if q['source_id'] == r['source_id'] else q for q in Q]
            got = outside_faults(out, TP, Q2, T)[0]
            mine = [m for c, m in got if c == 'e']
            ok += bool(mine)
            print(f'  {"refused" if mine else "NOT REFUSED"}: a quotation of {r["source_id"]} with one word changed (condition e)')
            n0, mk0, used0 = page_count(TP[r['source_id']], [q for q in Q if q['source_id'] == r['source_id']], T)[:3]
            pieces, i = [], 0
            while n0 + 4 * len(pieces) <= OUTSIDE + 4 and i < len(w) - 4:
                seg = w[i:i + 4]
                if all(re.fullmatch(r'[A-Za-z]{3,}', x) for x in seg) and not (set(range(len(plain(' '.join(w[:i]))), len(plain(' '.join(w[:i]))) + 4)) & (mk0 | used0)):
                    pieces.append(' '.join(seg))
                    i += 8
                else:
                    i += 1
            T3 = dict(T)
            T3['LIMITS.md'] = T3.get('LIMITS.md', '') + '\nThe page reads "' + ' ... '.join(pieces) + '".\n'
            got = outside_faults(out, TP, Q, T3)[0]
            mine = [m for c, m in got if c == 'j']
            ok += bool(mine)
            print(f'  {"refused" if mine else "NOT REFUSED"}: a quotation marked as from {r["source_id"]}, in pieces of four words, '
                  f'put into a copy of LIMITS.md (condition j: a marked quotation counts at any length)')
            pieces6 = []
            k = len(w) // 2
            while len(pieces6) < 1 and k < len(w) - 6:
                seg = w[k:k + 6]
                if all(re.fullmatch(r'[A-Za-z]{3,}', x) for x in seg):
                    pieces6.append(' '.join(seg))
                k += 1
            T4 = dict(T)
            T4['LIMITS.md'] = T4.get('LIMITS.md', '') + '\n' + ' '.join(pieces6) + '\n'
            n4 = page_count(TP[r['source_id']], [q for q in Q if q['source_id'] == r['source_id']], T4)[0]
            ok += n4 == n0
            print(f'  {"not counted" if n4 == n0 else "COUNTED"}: a run of six words of {r["source_id"]}, not in quotation marks, put into a copy '
                  f'of LIMITS.md (a shorter run is printed for the eye, not counted)')
        nplants = len(PLANTS) + 4 * len(out)
    else:
        nplants = len(PLANTS)
        print('  the two plants on the pages not copied here: NOT TESTED (no --pages folder given)')
    # plants on the record, the table in LIMITS.md and claims.tsv
    R0 = {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    more = []
    R1 = dict(R0, **{'F.reports_WHO': str(int(R0['F.reports_WHO']) + 1)})
    more.append(('a changed count of the firm\'s side in record.tsv', 'm', firm_faults(els, R=R1)))
    S1 = [dict(r) for r in tsv(F / 'record' / 'firm_side.tsv')]
    S1[0]['other_reports_that_list_it'] = str(int(S1[0]['other_reports_that_list_it']) + 1)
    more.append(('a changed cell of record/firm_side.tsv', 'm', firm_faults(els, side_rows=S1)))
    lim = (F / 'LIMITS.md').read_text(encoding='utf-8') if (F / 'LIMITS.md').exists() else ''
    more.append(('a changed row of the table in LIMITS.md', 'm', firm_faults(els, limits=re.sub(r'\| (\d+) of (\d+) \|', lambda m: f'| {int(m.group(1)) + 1} of {m.group(2)} |', lim, count=1))))
    if len(CL) >= 2:
        T = claim_rows()
        i, j = next((i, j) for i in range(len(CL)) for j in range(i + 1, len(CL)) if CL[i]['rests_on'] != CL[j]['rests_on'])
        CL2 = [dict(r) for r in CL]
        CL2[i]['rests_on'], CL2[j]['rests_on'] = CL[j]['rests_on'], CL[i]['rests_on']
        more.append(('two sentences of claims.tsv with their rows swapped', 'claims', claims_faults(CL2)))
        CL3 = [dict(r) for r in CL]
        extra = next(k for k in T if k.startswith('record.tsv ') and not any(holds(T[k], f) for f in claim_facts(CL3[0]['sentence'])))
        CL3[0]['rests_on'] += '; ' + extra
        more.append(('a sentence of claims.tsv resting on a row that holds none of its facts', 'claims', claims_faults(CL3)))
    M1 = {m: (F / m).read_text(encoding='utf-8') for m in MANIFESTS if (F / m).exists()}
    if len(M1) == 2:
        sha_tsv = __import__('hashlib').sha256(M1['MANIFEST.tsv'].encode()).hexdigest()
        more.append(('MANIFEST.sha256 listing MANIFEST.tsv', 'manifest', manifest_faults(dict(M1, **{'MANIFEST.sha256': M1['MANIFEST.sha256'] + f'{sha_tsv}  MANIFEST.tsv\n'}))))
        sha_sha = __import__('hashlib').sha256(M1['MANIFEST.sha256'].encode()).hexdigest()
        more.append(('MANIFEST.tsv listing MANIFEST.sha256', 'manifest', manifest_faults(dict(M1, **{'MANIFEST.tsv': M1['MANIFEST.tsv'] + f'MANIFEST.sha256\t{sha_sha}\t{len(M1["MANIFEST.sha256"])}\n'}))))
        more.append(('a file of the entry left out of MANIFEST.sha256', 'manifest', manifest_faults(dict(M1, **{'MANIFEST.sha256': ''.join(M1['MANIFEST.sha256'].splitlines(True)[1:])}))))
    else:
        more.append(('the manifest plants (no manifests in the entry)', 'manifest', []))
    RP = [dict(r) for r in tsv(F / 'record' / 'firm_reports.tsv')]
    RP[0]['read_from_sha256'] = ''
    more.append(('an empty read_from_sha256 cell in record/firm_reports.tsv', 'sha', sha_faults({'record/firm_reports.tsv': RP})))
    for what, cond, got in more:
        mine = [m for c, m in got if c == cond]
        ok += bool(mine)
        print(f'  {"refused" if mine else "NOT REFUSED"}: {what} (condition {cond})')
    nplants += len(more)
    print(f'planted faults: {ok} of {nplants} refused')
    bad += nplants - ok
    print('check:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
