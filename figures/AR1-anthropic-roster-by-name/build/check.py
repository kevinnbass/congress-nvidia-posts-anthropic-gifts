"""Tests this folder: (1) every table, record.tsv, quotes.tsv and elements.tsv equal, byte for byte, what build/make_record.py makes
from record/lda/*.json, build/rule_words.tsv and record/council.tsv; (2) the counts again, by a second count written here; (3) the drawn
texts against the filings' and the release's words; (4) words the card and the claims must not hold; (5) that no covered position names
an intelligence or armed services committee, with its control: a wider scan of shortened committee forms must find the three wordings
LIMITS.md names on Anthropic's side and "HASC" on Nvidia's; (6) the headline, the foot's second line and the committee sentence as the
tables and LIMITS.md must carry them; (7) that the entry holds the release's drawn pieces only; (8) the picture's size and page; then
plants faults, each of which a test must refuse.
Usage: python3 -I -B build/check.py      Reads only; writes nothing; last line PASS or FAIL."""
import json
import re
import struct
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import make_record as M  # noqa: E402

TABLES = ['record/rows.tsv', 'record/left_out.tsv', 'record/no_position.tsv', 'record/hits.tsv', 'record/near_words.tsv', 'record/mirror.tsv',
          'record/nvidia_rows.tsv', 'record.tsv', 'quotes.tsv', 'elements.tsv']
PRONOUN = re.compile(r'\b(he|him|his|she|her|hers|himself|herself)\b', re.I)
REFUSED = re.compile(r'\$|\bhired?\b|\bhiring\b|revolving|\bfeeding\b|\bdollars?\b', re.I)


def rows(s):
    ls = s.rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def load():
    D = {t: (F / t).read_text(encoding='utf-8') for t in TABLES}
    D['claims.tsv'] = (F / 'claims.tsv').read_text(encoding='utf-8')
    D['LIMITS.md'] = (F / 'LIMITS.md').read_text(encoding='utf-8')
    D['council'] = (F / 'record' / 'council.tsv').read_text(encoding='utf-8')
    D['record/nvidia_rows.tsv'] = (F / 'record' / 'nvidia_rows.tsv').read_text(encoding='utf-8')
    return D


def t_recount(D, made):
    return [f'{t} differs from what make_record.py makes' for t in TABLES if D[t] != made[t]]


def t_second_count(D):
    """A second count of the record.tsv numbers, straight from the pages, not through make_record's own loops."""
    X = []
    R = {r['id']: r['value'] for r in rows(D['record.tsv'])}
    W = M.tsv(HERE / 'rule_words.tsv')
    for c, pre in (('A', 'LA-'), ('N', 'LN-')):
        fil, ids, withp, picked = set(), set(), set(), set()
        for p in sorted((F / 'record' / 'lda').glob(pre + '*.json')):
            for f in json.loads(p.read_text(encoding='utf-8'))['results']:
                if f['filing_year'] == 2026 and f['filing_period'] == 'fourth_quarter':
                    continue
                fil.add(f['filing_uuid'])
                for a in f['lobbying_activities']:
                    for x in a['lobbyists']:
                        i = x['lobbyist']['id']
                        ids.add(i)
                        cp = (x['covered_position'] or '').strip()
                        if cp:
                            withp.add(i)
                            if M.hits(cp, W):
                                picked.add(i)
        for k, v in (('filings', len(fil)), ('lobbyists', len(ids)), ('with', len(withp)), ('picked', len(picked))):
            if str(v) != R.get(f'{c}.{k}'):
                X.append(f'{c}.{k}: record.tsv {R.get(c + "." + k)}, counted {v}')
    if R['A.drawn'] != str(int(R['A.picked']) - int(R['A.not_drawn'])):
        X.append('A.drawn is not A.picked less A.not_drawn')
    if R['C.members'] != str(len(rows(D['council']))):
        X.append('C.members')
    return X


def t_drawn(D):
    """Each lobbyists' row is a picked lobbyist, each drawn piece is in that lobbyist's wording, each red word is a match; each council row
    is a member, its words in the release's sentence; the counts on the band are record.tsv's."""
    X = []
    W = M.tsv(HERE / 'rule_words.tsv')
    E = {e['element_id']: e for e in rows(D['elements.tsv'])}
    R = {r['id']: r['value'] for r in rows(D['record.tsv'])}
    RW = rows(D['record/rows.tsv'])
    picked = {r['name_as_filed']: r for r in RW if r['result'] == 'picked'}
    drawn_names = {r['name_as_filed'] for r in RW if r['drawn'] == 'yes'}
    council = {c['name_as_printed']: c for c in rows(D['council'])}
    Q = [q['quotation'] for q in rows(D['quotes.tsv'])]
    L = sorted({k.split('.')[0] for k in E if re.match(r'L[0-9]+\.', k)})
    C = sorted({k.split('.')[0] for k in E if re.match(r'C[0-9]+\.', k)})
    names = [E[k + '.name']['text'] for k in L]
    for n in names:
        if n in picked and picked[n]['drawn'] != 'yes':
            X.append(f'{n} is drawn; record/rows.tsv says: {picked[n]["drawn"]}')
    if sorted(names) != sorted(drawn_names):
        X.append(f'lobbyists drawn {len(names)}, rows drawn {len(drawn_names)}')
    if len(L) != int(R['A.drawn']):
        X.append('lobbyists drawn is not A.drawn')
    for k in L:
        n = E[k + '.name']['text']
        if n in council:
            X.append(f'{k}: a council member under the lobbyists heading')
        if n not in picked:
            X.append(f'{k}: {n} is not picked')
            continue
        words = E[k + '.words']['text']
        if not (words.startswith('"') and words.endswith('"')):
            X.append(f'{k}: words not marked as the filing\'s')
        body = words.strip('"')
        whole = [q for q in Q if all(p in q for p in re.split(r' \.\.\. |; |^\.\.\. | \.\.\.$', body) if p)]
        if not whole:
            X.append(f'{k}: drawn words found in no wording of quotes.tsv')
        elif not M.hits(whole[0], W):
            X.append(f'{k}: the wording holds no match of the list')
        for w in [w for w in E[k + '.words']['red_words'].split(' | ') if w]:
            if not any(h[4].lower() == w.lower() for h in M.hits(w, W)):
                X.append(f'{k}: red word {w!r} is not a match of the list')
    for k in C:
        n = E[k + '.name']['text']
        if n not in council:
            X.append(f'{k}: {n} is not a council member')
            continue
        pcs = [p for p in E[k + '.words']['text'].strip('"').split(' ... ') if p]
        if not any(all(p in q for p in pcs) for q in Q):
            X.append(f'{k}: words not in the release\'s sentence')
    if len(C) != int(R['C.members']):
        X.append('council rows drawn is not C.members')
    for k, r in (('band.1n', 'A.lobbyists'), ('band.2n', 'A.with'), ('band.3n', 'A.picked')):
        if E[k]['text'] != R[r]:
            X.append(f'{k} is {E[k]["text"]}, record.tsv {R[r]}')
    if f'And {R["A.not_drawn"]} more picked' not in E['foot.2']['text']:
        X.append('foot.2 does not say how many more are picked')
    return X


def t_words(D):
    X = []
    for e in rows(D['elements.tsv']):
        t = e['text']
        if REFUSED.search(t):
            X.append(f'{e["element_id"]}: refused word {REFUSED.search(t).group(0)!r}')
        if PRONOUN.search(t):
            X.append(f'{e["element_id"]}: pronoun {PRONOUN.search(t).group(0)!r}')
    for c in rows(D['claims.tsv']):
        s = re.sub(r'"[^"]*"', '', c['sentence'])
        if REFUSED.search(s):
            X.append(f'claims {c["n"]}: refused word {REFUSED.search(s).group(0)!r}')
        if PRONOUN.search(s):
            X.append(f'claims {c["n"]}: pronoun {PRONOUN.search(s).group(0)!r}')
    if 'A covered position is a past post the disclosure law requires a lobbyist to list; it does not say what the person does for the client.' not in D['LIMITS.md']:
        X.append('LIMITS.md lacks the sentence on what a covered position is')
    return X


COMMITTEE = re.compile(r'armed|hpsci|ssci|sasc|hasc|intelligence\W{0,3}(?:committee|cmte|comm)|(?:committee|cmte|comm)\.?\s+on\s+intelligence', re.I)
SHORT = re.compile(r'House\s+Homeland|Cmte\.?\s+on\s+Homeland|Homeland\s+Sec\.?\s+Cmte|Approps\b|Appropriations|HASC|SASC|HPSCI|SSCI', re.I)
SHORT_NAMED = ['AGRELLA', 'CROGHAN', 'VREEBURG']   # the three names of the committee sentence (LIMITS.md point 10)


def t_committees(D, extra=()):
    """0 covered positions on Anthropic's filings name an intelligence or armed services committee in any spelling this scan reads;
    the control in the same test: the scan finds "HASC" on Nvidia's side, and the wider scan of shortened committee forms finds on
    Anthropic's side exactly the three lobbyists the committee sentence names."""
    X = []
    cps = [q for q in rows(D['quotes.tsv']) if q['place_in_the_source'].startswith('covered position')]
    n = sum(1 for q in cps if COMMITTEE.search(q['quotation'])) + sum(1 for w in extra if COMMITTEE.search(w))
    if n:
        X.append(f'{n} covered positions name an intelligence or armed services committee')
    nv = [r for r in rows(D['record/nvidia_rows.tsv']) if COMMITTEE.search(r['covered_position_newest'])]
    if not nv:
        X.append('control: the scan finds no committee on Nvidia\'s side ("HASC" expected)')
    found = sorted({re.search(r'\(([^()]*)\)', q['place_in_the_source']).group(1).split()[-1] for q in cps if SHORT.search(q['quotation'])})
    if found != SHORT_NAMED:
        X.append(f'control: the shortened committee forms are in the wordings of {found}, the sentence names {SHORT_NAMED}')
    return X


OLD_CLAIM = re.compile(r'Among them: a|\baides\b|adds 11 more|\bits own filings\b|their own filings|came from')


def t_strings(D):
    """The headline, the foot's second line and the committee sentence, letter for letter as build/make_record.py holds them, where the
    entry must carry them; earlier wordings of the claim in no sentence."""
    X = []
    E = {e['element_id']: e for e in rows(D['elements.tsv'])}
    if E['h1']['text'] != M.HEADLINE:
        X.append(f'h1 is not the headline: {E["h1"]["text"][:60]!r}')
    if E['foot.2']['text'] != M.FOOT2:
        X.append(f'foot.2 is not the foot: {E["foot.2"]["text"][:60]!r}')
    if not D['LIMITS.md'].startswith('# Limits: ' + M.HEADLINE + '\n'):
        X.append('LIMITS.md is not titled by the headline')
    if M.COMMITTEE_WORDS not in D['LIMITS.md']:
        X.append('LIMITS.md: the committee zero without its control in the same sentence')
    R = {r['id']: r for r in rows(D['record.tsv'])}
    if M.COMMITTEE_WORDS not in R['A.committee_words']['what']:
        X.append('record.tsv A.committee_words: the zero without its control')
    for c in rows(D['claims.tsv']):
        if OLD_CLAIM.search(re.sub(r'"[^"]*"', '', c['sentence'])):
            X.append(f'claims {c["n"]}: earlier wording {OLD_CLAIM.search(c["sentence"]).group(0)!r}')
    return X


def t_release(D):
    """The entry holds the release's drawn pieces only: council.tsv has no column of whole sentences, and every quotation of the release
    in quotes.tsv is exactly one member's drawn words."""
    X = []
    head = D['council'].split('\n', 1)[0].split('\t')
    if head != ['order', 'name_as_printed', 'words_drawn', 'source_id']:
        X.append(f'record/council.tsv columns {head}')
    C = rows(D['council'])
    drawn = [c['words_drawn'] for c in C]
    rel = [q for q in rows(D['quotes.tsv']) if q['source_id'] == 'REL']
    for q in rel:
        if q['quotation'] not in drawn:
            X.append(f'quotes.tsv holds words of the release that are not a drawn piece: {q["quotation"][:50]!r}')
    if len(rel) != len(C):
        X.append(f'{len(rel)} quotations of the release, {len(C)} members')
    return X


def t_figure():
    X = []
    b = (F / 'figure.png').read_bytes()
    w, h = struct.unpack('>II', b[16:24])
    if (w, h) != (3000, 3000):
        X.append(f'figure.png is {w} by {h}')
    html = (F / 'figure.html').read_text(encoding='utf-8')
    for e in rows((F / 'elements.tsv').read_text(encoding='utf-8')):
        if e['size_px_on_1500'] != '0' and f'id="{e["element_id"]}"' not in html:
            X.append(f'{e["element_id"]} not in figure.html')
    return X


def run(D, made, extra=()):
    return {'recount': t_recount(D, made), 'second count': t_second_count(D), 'drawn': t_drawn(D), 'words': t_words(D),
            'committees': t_committees(D, extra), 'strings': t_strings(D), 'release': t_release(D)}


def plants(D, made):
    """Each plant changes a copy of the files; the named test must refuse it."""
    out = []

    def plant(name, test, change, extra=()):
        P = dict(D)
        change(P)
        try:
            X = run(P, made, extra)[test]
        except Exception as ex:  # a crash is not a fault caught
            X = []
            name += f' (crashed: {type(ex).__name__})'
        out.append((name, bool(X)))

    def el(P, k, new):
        P['elements.tsv'] = '\n'.join(l if not l.startswith(k + '\t') else '\t'.join(l.split('\t')[:2] + [new] + l.split('\t')[3:])
                                      for l in P['elements.tsv'].split('\n'))
    E = {e['element_id']: e for e in rows(D['elements.tsv'])}
    plant('a picked person dropped from the picture', 'drawn', lambda P: P.__setitem__('elements.tsv', '\n'.join(l for l in P['elements.tsv'].split('\n') if not l.startswith('L05.'))))
    plant("a member's personal office picked", 'drawn', lambda P: el(P, 'L10.words', '"Chief of Staff, Rep. Will Hurd (2015-2018)"'))
    plant('a dollar figure on the card', 'words', lambda P: el(P, 'foot.1', E['foot.1']['text'] + ' $4,500.'))
    plant('the word "hired" in a claim', 'words', lambda P: P.__setitem__('claims.tsv', P['claims.tsv'].replace('lobbying filings name 49', 'lobbying filings name 49 hired', 1)))
    plant('a pronoun on the card', 'words', lambda P: el(P, 'L02.meta', 'her firm, BALLARD PARTNERS, from 2026 Q3:'))
    plant("a council member under the lobbyists' heading", 'drawn', lambda P: el(P, 'L13.name', 'David S. Cohen'))
    plant('a changed word in a covered position', 'drawn', lambda P: el(P, 'L13.words', E['L13.words']['text'].replace('Senior', 'Chief')))
    plant('a number the picture prints changed (49 to 48)', 'drawn', lambda P: el(P, 'band.1n', '48'))
    plant('a count in record.tsv changed', 'second count', lambda P: P.__setitem__('record.tsv', P['record.tsv'].replace('A.with\t39', 'A.with\t38')))
    plant('a table cell changed', 'recount', lambda P: P.__setitem__('record/left_out.tsv', P['record/left_out.tsv'].replace('Rep. Mike Rogers', 'Rep. Mike Rogers (Intelligence)')))
    plant('a covered position naming an armed services committee', 'committees', lambda P: None, ('Professional Staff, Senate Armed Services Committee',))
    plant('a covered position naming the intelligence committee', 'committees', lambda P: None, ('Staff Director, House Intelligence Cmte',))
    plant('the LIMITS sentence on covered positions taken out', 'words', lambda P: P.__setitem__('LIMITS.md', P['LIMITS.md'].replace('it does not say what the person does for the client.', '')))
    williams = ('L12.name\t25\tJAMES WILLIAMS\t\trecord/rows.tsv lobbyist 153955\nL12.meta\t23\tFIERCE GOVERNMENT RELATIONS, from 2026 Q2:\t\trecord/rows.tsv lobbyist 153955\n'
                'L12.words\t23\t"Sen. Finance Cmte: Sr Tax/Econ Policy Adv & Tax/IRS Subcmte Staff Dir ..."\tIRS\tquotes.tsv lobbyist 153955; record/hits.tsv\nL12.g\t0\t3\t\trecord/rows.tsv order_group\n')
    plant('JAMES WILLIAMS drawn', 'drawn', lambda P: P.__setitem__('elements.tsv', P['elements.tsv'].replace('L13.name\t', williams + 'L13.name\t', 1)))
    plant('the old headline', 'strings', lambda P: el(P, 'h1', "Anthropic's lobbyists and advisers, by the past government posts its own filings and release list"))
    plant('the old foot', 'strings', lambda P: el(P, 'foot.2', 'And 2 more picked, listed in the entry: two lobbyists of one firm whose filings carry the same words, word for word.'))
    plant('a whole sentence of the release in the entry', 'release', lambda P: P.__setitem__('quotes.tsv', P['quotes.tsv'].replace('former Deputy Director of CIA\tREL', 'David S. Cohen, former Deputy Director of CIA and more of the same sentence.\tREL', 1)))
    plant("the claim's old words", 'strings', lambda P: P.__setitem__('claims.tsv', P['claims.tsv'].replace('Among the posts: CIA clandestine service officer', 'Among them: a CIA clandestine service officer', 1)))
    plant('the committee zero without its control', 'strings', lambda P: P.__setitem__('LIMITS.md', P['LIMITS.md'].replace(M.COMMITTEE_WORDS, '0 matches.')))
    plant('the committee scan with its control taken away (no "HASC" on Nvidia\'s side)', 'committees', lambda P: P.__setitem__('record/nvidia_rows.tsv', P['record/nvidia_rows.tsv'].replace('HASC, Prof. Staff', 'Prof. Staff')))
    return out


def main():
    D = load()
    made = M.build()
    X = run(D, made)
    X['figure'] = t_figure()
    bad = 0
    for k, v in X.items():
        for x in v:
            print('  FAULT', k + ':', x)
        print(f'{k}: {len(v)} faults')
        bad += len(v)
    P = plants(D, made)
    for n, caught in P:
        print(('  refused: ' if caught else '  NOT REFUSED: ') + n)
    caught = sum(1 for _, c in P if c)
    print(f'planted faults: {caught} of {len(P)} refused')
    ok = bad == 0 and caught == len(P)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
