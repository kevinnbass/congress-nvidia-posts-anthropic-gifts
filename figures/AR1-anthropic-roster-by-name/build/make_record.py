"""Makes every table of this folder from the saved lda.gov pages (record/lda/*.json), the word list (build/rule_words.tsv) and the
council table (record/council.tsv): record/rows.tsv, record/left_out.tsv, record/no_position.tsv, record/hits.tsv,
record/near_words.tsv, record/mirror.tsv, record/nvidia_rows.tsv, record.tsv, quotes.tsv and elements.tsv.
Usage: python3 -I -B build/make_record.py --outdir <new folder>
Writes only into that folder, refuses a file that exists, removes nothing. build/check.py imports build() and compares."""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
QN = {'first_quarter': 'Q1', 'second_quarter': 'Q2', 'third_quarter': 'Q3', 'fourth_quarter': 'Q4'}
CUT = 120
SAME_WORDS_NOTE = 'not drawn: the same words, word for word, as another lobbyist of the same registrant'
LETTERS_NOTE = "not drawn: matched only by letters inside a subcommittee's name"
SUBCMTE = re.compile(r'\s+(?:Subcmte|Subcommittee|Subcomm)\b')
HEADLINE = "Anthropic's lobbyists and advisory council, by the past government posts the filings and its release list"
FOOT2 = ("And 3 more picked, listed in the entry: two lobbyists of one firm whose filings carry the same words, word for word, "
         "and one matched only by letters inside a Senate subcommittee's name.")
COMMITTEE_WORDS = ("0 matches by the list's spellings; three lobbyists' wordings name the House Homeland Security Committee or House "
                   "Appropriations in shortened forms (VREEBURG, CROGHAN, AGRELLA).")
NEAR = ['Dept', 'Homeland', 'Approps', 'Asst', 'President', 'DOD', 'Comm', 'Cmte', 'Sec.', 'Defense', 'Security', 'State',
        'Commerce', 'Justice', 'Judiciary', 'Treasury', 'Ambassador', 'NSA', 'Intelligence', 'White House', 'Cabinet']


def tsv(p):
    ls = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def table(head, rows):
    for r in rows:
        for v in r:
            assert '\t' not in str(v) and '\n' not in str(v), v
    return '\t'.join(head) + '\n' + ''.join('\t'.join(str(v) for v in r) + '\n' for r in rows)


# ---------------------------------------------------------------- the rule (RULE: build/rule_words.tsv)
def _rx(w):
    t = re.escape(w['term'])
    return re.compile(r'(?<![A-Za-z0-9])' + t + r'(?![A-Za-z0-9])', 0 if w['kind'] == 'letters' else re.I)


def hits(text, words):
    """(start, end, group, kind, term) in reading order: masks first, then committees (their spans blanked), then the rest;
    a longer phrase that covers a shorter hit keeps the longer one only."""
    s = text
    def blank(a, b):
        nonlocal s
        s = s[:a] + ' ' * (b - a) + s[b:]
    for w in [w for w in words if w['group'] == '0']:
        for m in _rx(w).finditer(s):
            blank(m.start(), m.end())
    com = []
    for w in [w for w in words if w['group'] == '4']:
        com += [(m.start(), m.end(), 4, w['kind'], w['term']) for m in _rx(w).finditer(s)]
        for h in com:
            blank(h[0], h[1])
    found = []
    for w in [w for w in words if w['group'] in ('1', '2', '3')]:
        found += [(m.start(), m.end(), int(w['group']), w['kind'], w['term']) for m in _rx(w).finditer(s)]
    found.sort(key=lambda h: (h[0], -(h[1] - h[0])))
    kept = []
    for h in found:
        if not any(k[0] <= h[0] and h[1] <= k[1] for k in kept):
            kept.append(h)
    return sorted(com + kept)


def spans(text, sep, a=0, b=None):
    b = len(text) if b is None else b
    out, i = [], a
    for j in [m.start() for m in re.finditer(re.escape(sep), text[a:b])] + [b - a]:
        x, y = i, a + j
        seg = text[x:y]
        x += len(seg) - len(seg.lstrip())
        y -= len(seg) - len(seg.rstrip())
        if y > x:
            out.append((x, y))
        i = a + j + len(sep)
    return out


def drawn(text, H):
    """The parts at ';' that hold a hit; a part over CUT characters is cut at '|' and then ',' to the pieces that hold a hit."""
    inside = lambda p: [h for h in H if p[0] <= h[0] and h[1] <= p[1]]
    P = [p for p in spans(text, ';') if inside(p)]
    out = []
    for p in P:
        if p[1] - p[0] <= CUT:
            out.append([p])
            continue
        Q = [q for q in spans(text, '|', *p) if inside(q)]
        R = []
        for q in Q:
            R += [q] if q[1] - q[0] <= CUT else [r for r in spans(text, ',', *q) if inside(r)]
        out.append(R)
    return out


def letters_in_a_subcommittee(text, h):
    """A match of a 'letters' term that is followed at once by the word Subcmte, Subcommittee or Subcomm."""
    return h[3] == 'letters' and bool(SUBCMTE.match(text, h[1]))


def group_of(H, pieces):
    inP = [h for h in H if any(a <= h[0] and h[1] <= b for a, b in pieces)]
    spelled = [h[2] for h in inP if h[3] == 'phrase']
    return min(spelled) if spelled else min(h[2] for h in inP)


# ---------------------------------------------------------------- the filings
def pages():
    out = []
    for p in sorted((F / 'record' / 'lda').glob('*.json')):
        for f in json.loads(p.read_text(encoding='utf-8'))['results']:
            if not (2023 <= f['filing_year'] <= 2026) or (f['filing_year'] == 2026 and f['filing_period'] == 'fourth_quarter'):
                continue
            out.append((p.stem, f))
    return out


def lobbyists(client):
    """client 'LA' (Anthropic) or 'LN' (Nvidia): {id: dict}."""
    L = {}
    seen = set()
    for sid, f in pages():
        if not sid.startswith(client + '-'):
            continue
        assert f['filing_uuid'] not in seen, f['filing_uuid']
        seen.add(f['filing_uuid'])
        q = f'{f["filing_year"]} {QN[f["filing_period"]]}'
        day = f['dt_posted'][:10]
        for a in f['lobbying_activities']:
            for x in a['lobbyists']:
                lb = x['lobbyist']
                d = L.setdefault(lb['id'], {'id': lb['id'], 'names': {}, 'reg': {}, 'quarters': set(), 'filings': set(), 'words': {}})
                name = ' '.join(v for v in (lb['first_name'], lb['middle_name'], lb['last_name'], lb['suffix']) if v)
                d['names'][name] = max(d['names'].get(name, ''), f['dt_posted'])
                d['reg'][f['registrant']['name']] = f['registrant']['id']
                d['quarters'].add(q)
                d['filings'].add(f['filing_uuid'])
                cp = (x['covered_position'] or '').strip()
                if cp:
                    w = d['words'].setdefault(cp, [])
                    if (f['dt_posted'], f['filing_uuid'], sid) not in w:
                        w.append((f['dt_posted'], f['filing_uuid'], sid))
    return L, seen


def qkey(q):
    y, n = q.split()
    return (int(y), int(n[1]))


def classify(client, words):
    L, filings = lobbyists(client)
    rows = []
    for d in L.values():
        d['name'] = max(d['names'], key=lambda n: d['names'][n])
        d['first'] = min(d['quarters'], key=qkey)
        d['in_house'] = any(r in ('ANTHROPIC', 'NVIDIA CORPORATION') for r in d['reg'])
        if not d['words']:
            d['result'] = 'no covered position entered'
            rows.append(d)
            continue
        d['newest'] = max(d['words'], key=lambda w: max(d['words'][w]))
        d['newest_at'] = max(d['words'][d['newest']])
        d['picked_on'] = [w for w in d['words'] if hits(w, words)]
        d['result'] = 'picked' if d['picked_on'] else 'left out'
        if d['picked_on']:
            H = hits(d['newest'], words)
            if not H:  # the newest wording holds no hit: draw the newest wording that does
                d['draw_from'] = max(d['picked_on'], key=lambda w: max(d['words'][w]))
                H = hits(d['draw_from'], words)
            else:
                d['draw_from'] = d['newest']
            parts = drawn(d['draw_from'], H)
            flat = [p for ps in parts for p in ps]
            d['group'] = group_of(H, flat)
            d['hits'] = H
            d['parts'] = parts
        rows.append(d)
    # two lobbyists of one registrant whose wordings are the same, word for word: neither is drawn
    for d in rows:
        d['drawn'] = d['result'] == 'picked'
        d['why_not'] = ''
    for d in rows:
        for e in rows:
            if d is not e and d['result'] == e['result'] == 'picked' and d['draw_from'] == e['draw_from'] and set(d['reg']) & set(e['reg']):
                d['drawn'] = False
                d['why_not'] = 'same'
    # a picked lobbyist whose every match, in every wording, is letters inside a subcommittee's name: picked and counted, not drawn
    for d in rows:
        if d['drawn'] and all(letters_in_a_subcommittee(w, h) for w in d['picked_on'] for h in hits(w, words)):
            d['drawn'] = False
            d['why_not'] = 'letters'
    return rows, filings


def words_text(d):
    """The drawn spans in order; '...' marks every place where words of the wording are left out (before, between, after)."""
    t = d['draw_from']
    S = [p for ps in d['parts'] for p in ps]
    out = '... ' if t[:S[0][0]].strip() else ''
    for i, (a, b) in enumerate(S):
        if i:
            out += '; ' if t[S[i - 1][1]:a].strip() == ';' else ' ... '
        out += t[a:b]
    return out + (' ...' if t[S[-1][1]:].strip() else '')


def red_words(d):
    t = d['draw_from']
    flat = [p for ps in d['parts'] for p in ps]
    return [t[h[0]:h[1]] for h in d['hits'] if any(a <= h[0] and h[1] <= b for a, b in flat)]


def firm(d):
    return "Anthropic's own reports" if d['in_house'] else ' and '.join(sorted(d['reg']))


def order(rows):
    return sorted([d for d in rows if d['result'] == 'picked'], key=lambda d: (d['group'], qkey(d['first']), d['name']))


# ---------------------------------------------------------------- everything
def build():
    W = tsv(HERE / 'rule_words.tsv')
    A, fa = classify('LA', W)
    N, fn = classify('LN', W)
    C = tsv(F / 'record' / 'council.tsv')
    out = {}
    picked = order(A)
    drawn_rows = [d for d in picked if d['drawn']]
    not_drawn = [d for d in picked if not d['drawn']]
    # element numbers: the picked rows in order, the two of the same words left out; a row not drawn keeps its number unused
    numbered = [(i, d) for i, d in enumerate([d for d in picked if d['why_not'] != 'same'], 1) if d['drawn']]

    def qs(d):
        return ', '.join(sorted(d['quarters'], key=qkey))
    head = ['lobbyist_id', 'name_as_filed', 'registrant_as_filed', 'in_house', 'quarters_on_the_filings', 'first_quarter', 'filings',
            'result', 'order_group', 'drawn', 'covered_position_newest', 'newest_filing', 'newest_posted_day', 'wordings']
    R = []
    for d in sorted(A, key=lambda d: (d['result'] != 'picked', d['name'])):
        R.append([d['id'], d['name'], ' and '.join(sorted(d['reg'])), 'yes' if d['in_house'] else 'no', qs(d), d['first'], len(d['filings']),
                  d['result'], d.get('group', ''), ('yes' if d['drawn'] else ({'same': SAME_WORDS_NOTE, 'letters': LETTERS_NOTE}[d['why_not']] if d['result'] == 'picked' else 'no')),
                  d.get('newest', ''), d['newest_at'][1] if d['words'] else '', d['newest_at'][0][:10] if d['words'] else '', len(d['words'])])
    out['record/rows.tsv'] = table(head, R)
    out['record/left_out.tsv'] = table(['lobbyist_id', 'name_as_filed', 'registrant_as_filed', 'covered_position_newest', 'newest_filing', 'newest_posted_day'],
                                       [[d['id'], d['name'], ' and '.join(sorted(d['reg'])), d['newest'], d['newest_at'][1], d['newest_at'][0][:10]]
                                        for d in sorted(A, key=lambda d: d['name']) if d['result'] == 'left out'])
    out['record/no_position.tsv'] = table(['lobbyist_id', 'name_as_filed', 'registrant_as_filed', 'quarters_on_the_filings'],
                                          [[d['id'], d['name'], ' and '.join(sorted(d['reg'])), qs(d)] for d in sorted(A, key=lambda d: d['name'])
                                           if d['result'] == 'no covered position entered'])
    HR = []
    for d in sorted(A, key=lambda d: d['name']):
        for w in d['words']:
            for h in hits(w, W):
                HR.append([d['id'], d['name'], max(d['words'][w])[1], h[4], h[3], h[2], w[h[0]:h[1]], 'yes' if w == d.get('draw_from') else 'no'])
    out['record/hits.tsv'] = table(['lobbyist_id', 'name_as_filed', 'filing', 'term', 'kind', 'group', 'words_matched', 'in_the_drawn_wording'], HR)
    NR = []
    for d in sorted(A, key=lambda d: d['name']):
        for w in d['words']:
            hs = hits(w, W)
            for nw in NEAR:
                for m in re.finditer(re.escape(nw), w, re.I):
                    if not any(h[0] <= m.start() < h[1] for h in hs):
                        NR.append([d['id'], d['name'], d['result'], nw, w[max(0, m.start() - 30):m.end() + 30], max(d['words'][w])[1]])
    out['record/near_words.tsv'] = table(['lobbyist_id', 'name_as_filed', 'result', 'near_word', 'words_around_it', 'filing'], NR)

    def counts(rows, filings):
        return [len(filings), len(rows), sum(1 for d in rows if d['words']), sum(1 for d in rows if d['result'] == 'picked')]
    ca, cn = counts(A, fa), counts(N, fn)
    out['record/mirror.tsv'] = table(['client', 'pages', 'filings', 'lobbyists_by_id', 'with_a_covered_position', 'picked_by_the_word_list'],
                                     [['Anthropic', 'LA-2023-1 to LA-2026-2'] + ca, ['Nvidia', 'LN-2023-1 to LN-2026-1'] + cn])
    out['record/nvidia_rows.tsv'] = table(['lobbyist_id', 'name_as_filed', 'registrant_as_filed', 'result', 'covered_position_newest', 'newest_filing'],
                                          [[d['id'], d['name'], ' and '.join(sorted(d['reg'])), d['result'], d.get('newest', ''),
                                            d['newest_at'][1] if d['words'] else ''] for d in sorted(N, key=lambda d: d['name'])])
    RT = [['A.filings', ca[0], "filings whose client is Anthropic, 2023 to the third quarter of 2026", 'record/lda/LA-*.json'],
          ['A.lobbyists', ca[1], 'lobbyists named on them, by lda.gov lobbyist id', 'record/rows.tsv'],
          ['A.with', ca[2], 'of them, with a covered position entered on at least one filing', 'record/rows.tsv'],
          ['A.none', ca[1] - ca[2], 'of them, with none entered on any filing', 'record/no_position.tsv'],
          ['A.picked', ca[3], 'picked by the word list', 'record/rows.tsv; build/rule_words.tsv'],
          ['A.left', ca[2] - ca[3], 'with a covered position, left out by the word list', 'record/left_out.tsv'],
          ['A.drawn', len(drawn_rows), 'picked and drawn', 'record/rows.tsv'],
          ['A.not_drawn', len(not_drawn), 'picked, not drawn: two with the same words, word for word, as another lobbyist of the same registrant; one matched only by letters inside a subcommittee\'s name', 'record/rows.tsv'],
          ['N.filings', cn[0], 'filings whose client is Nvidia, 2023 to the third quarter of 2026', 'record/lda/LN-*.json'],
          ['N.lobbyists', cn[1], 'lobbyists named on them, by lda.gov lobbyist id', 'record/nvidia_rows.tsv'],
          ['N.with', cn[2], 'of them, with a covered position entered on at least one filing', 'record/nvidia_rows.tsv'],
          ['N.picked', cn[3], 'picked by the same word list', 'record/nvidia_rows.tsv; build/rule_words.tsv'],
          ['C.members', len(C), "members of Anthropic's National Security and Public Sector Advisory Council named in its release of Aug. 27, 2025", 'record/council.tsv'],
          ['A.committee_words', sum(1 for d in A for w in d['words'] for h in hits(w, W) if h[2] == 4),
           'hits on a committee of the list (intelligence, armed services, homeland security, foreign affairs or relations, appropriations, the China select committee) in any covered position. In words: ' + COMMITTEE_WORDS, 'record/hits.tsv'],
          ['A.not_drawn_same', sum(1 for d in not_drawn if d['why_not'] == 'same'), 'picked, not drawn: the same words, word for word, as another lobbyist of the same registrant', 'record/rows.tsv'],
          ['A.not_drawn_letters', sum(1 for d in not_drawn if d['why_not'] == 'letters'), "picked, not drawn: matched only by letters inside a subcommittee's name", 'record/rows.tsv']]
    out['record.tsv'] = table(['id', 'value', 'what', 'source'], RT)
    Q = []
    for d in sorted(A, key=lambda d: d['name']):
        for w, occ in sorted(d['words'].items(), key=lambda z: max(z[1])):
            last, first = max(occ), min(occ)
            Q.append([w, last[2], f'covered position of lobbyist {d["id"]} ({d["name"]}), filing {last[1]} posted {last[0][:10]}'
                      + (f'; the same words on {len(occ) - 1} other filings, first posted {first[0][:10]}' if len(occ) > 1 else '')])
    for c in C:  # the drawn words only ('...' where the release's words are left out); the release itself is at its address in sources.tsv
        Q.append([c['words_drawn'], c['source_id'], f'the drawn words of the paragraph on {c["name_as_printed"]}'])
    out['quotes.tsv'] = table(['quotation', 'source_id', 'place_in_the_source'], Q)
    out['elements.tsv'] = elements(ca, numbered, not_drawn, C)
    return out


def elements(ca, rows, not_drawn, C):
    E = [['h1', 48, HEADLINE, '', 'record.tsv'],
         ['band.1n', 64, str(ca[1]), '', 'A.lobbyists'],
         ['band.1t', 23, "lobbyists named on Anthropic's lobbying filings", '', 'A.lobbyists'],
         ['band.2n', 64, str(ca[2]), '', 'A.with'],
         ['band.2t', 23, 'of them list a past government post (a covered position)', '', 'A.with'],
         ['band.3n', 64, str(ca[3]), '', 'A.picked'],
         ['band.3t', 23, 'of those match a published word list of security, White House, department and committee posts', '', 'A.picked; build/rule_words.tsv'],
         ['date', 23, 'As filed through the third quarter of 2026; pages saved Dec. 10, 2026.', '', 'sources.tsv'],
         ['hd.L', 24, "LOBBYISTS NAMED ON ANTHROPIC'S LOBBYING FILINGS: THE PAST POST, IN THE FILING'S WORDS. IN RED, THE WORDS THE LIST MATCHED", '', 'record/rows.tsv'],
         ['hd.R', 24, "ITS ADVISORY COUNCIL, NOT LOBBYISTS: THE PAST POST, IN ITS RELEASE'S WORDS (AUG. 27, 2025)", '', 'record/council.tsv']]
    for i, d in rows:
        k = f'L{i:02d}'
        E.append([k + '.name', 25, d['name'], '', f'record/rows.tsv lobbyist {d["id"]}'])
        E.append([k + '.meta', 23, f"{firm(d)}, from {d['first']}:", '', f'record/rows.tsv lobbyist {d["id"]}'])
        E.append([k + '.words', 23, '"' + words_text(d) + '"', ' | '.join(red_words(d)), f'quotes.tsv lobbyist {d["id"]}; record/hits.tsv'])
        E.append([k + '.g', 0, str(d['group']), '', 'record/rows.tsv order_group'])
    for c in C:
        k = f'C{int(c["order"]):02d}'
        E.append([k + '.name', 25, c['name_as_printed'], '', 'record/council.tsv'])
        E.append([k + '.words', 23, '"' + c['words_drawn'] + '"', '', 'quotes.tsv; record/council.tsv'])
    E.append(['foot.1', 23, 'A covered position is a past post the disclosure law requires a filing to list; it does not say what the person does for the client.', '', 'LIMITS.md'])
    assert len(not_drawn) == 3 and sorted(d['why_not'] for d in not_drawn) == ['letters', 'same', 'same'], [d['why_not'] for d in not_drawn]
    assert FOOT2.startswith(f'And {len(not_drawn)} more picked')
    E.append(['foot.2', 23, FOOT2, '', 'A.not_drawn; A.not_drawn_same; A.not_drawn_letters'])
    E.append(['foot.3', 23, 'Sources: lda.gov; anthropic.com. Data, word list and code: github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts', '', 'sources.tsv'])
    return table(['element_id', 'size_px_on_1500', 'text', 'red_words', 'rests_on'], E)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    a = ap.parse_args()
    out = Path(a.outdir)
    made = build()
    for rel in made:
        if (out / rel).exists():
            sys.exit(f'refused: {rel} exists')
    for rel, s in made.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        with open(out / rel, 'x', encoding='utf-8') as fh:
            fh.write(s)
    print(f'make_record: {len(made)} files written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
