"""Makes the record of the three cards from the saved lda.gov pages in record/lda/ and the published roster's two tables
(record/roster_rows.tsv and record/roster_hits.tsv, byte for byte those of the roster entry AR1/AR2).
Writes, into the folder named by --out (default: this entry): record.tsv, record/reports.tsv, record/ballard_anthropic.tsv,
record/positions.tsv, record/chip_clients.tsv, record/issue_terms.tsv, record/firm_reports.tsv, record/firm_side.tsv,
record/two_lists.tsv, quotes.tsv. Every row of each names the files it was read from by their sha256 (column read_from_sha256).
The firm's side of each count (from all 47 saved pages of Ballard Partners' 2026 filings, record/lda/BP-2026-1.json to -47.json):
the quarterly reports one per client (by the register's client number) and quarter, the amended one where there is one, and where a
quarter has two filings and neither is an amendment, the one posted last (a termination after a report); registrations are not reports.
The clients of card 3's box: those whose issue words, on any of the firm's 2026 filings, hold a term of build/issue_terms.tsv (letters
matched in any case, anywhere in a word), in order of the number of terms matched, then by name as filed.
Every source page is first compared with its sha256 in sources.tsv; a page that differs stops the script.
Usage: python3 -I -B build/make_record.py [--out <folder>]
Writes only the files named; removes nothing. Last line: "make_record: PASS" or "make_record: FAIL"."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
ODNI = 'Director of National Intelligence (ODNI)'
BODIES = [('WHO', 'White House Office'), ('EOP', 'Executive Office of the President (EOP)'), ('NSC', 'Natl Security Council (NSC)'),
          ('ODNI', 'Director of National Intelligence (ODNI)'), ('DOD', 'Defense, Dept of (DOD)')]
LOBBYISTS = [('FOX', '155100', 'AMARYLLIS FOX KENNEDY'), ('KETCHEL', '152173', 'MICAH KETCHEL')]
# The cut of a covered position: the parts (split at ";") that hold one of these terms are drawn; "..." marks every place
# where words are left out (the form of the published roster). Card 1: the words the same report also prints in
# "Director of National Intelligence (ODNI)". Card 2: the two posts dated 2025 that name the White House and the State Department.
CUT = {'155100': ['National Intelligence'], '152173': ['State Dept.', 'White House']}
QUARTER = {'first_quarter': 'Q1', 'second_quarter': 'Q2', 'third_quarter': 'Q3', 'fourth_quarter': 'Q4'}
MONTHS = {'Q1': 'January to March', 'Q2': 'April to June', 'Q3': 'July to September', 'Q4': 'October to December'}


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:]]


def table(head, rows):
    for r in rows:
        for c in r:
            assert '\t' not in str(c) and '\n' not in str(c), c
    return '\t'.join(head) + '\n' + ''.join('\t'.join(str(c) for c in r) + '\n' for r in rows)


def cut(words, terms):
    parts = [p.strip() for p in words.split(';')]
    keep = [i for i, p in enumerate(parts) if any(t in p for t in terms)]
    out, last = '', None
    for i in keep:
        if last is None:
            out = ('... ' if i > 0 else '') + parts[i]
        else:
            out += ('; ' if i == last + 1 else ' ... ') + parts[i]
        last = i
    if last is not None and last < len(parts) - 1:
        out += ' ...'
    return out


def pieces_in_order(drawn, whole):
    """True when every piece of a cut (between "...") stands in the whole wording, in order."""
    at = 0
    for piece in [p.strip(' ;') for p in drawn.split('...')]:
        if not piece:
            continue
        i = whole.find(piece, at)
        if i < 0:
            return False
        at = i + len(piece)
    return True


def money(v):
    return '' if v in (None, '') else '$' + format(float(v), ',.2f')


def lname(l):
    return ' '.join(x for x in (l['lobbyist']['first_name'], l['lobbyist'].get('middle_name') or '', l['lobbyist']['last_name']) if x)


def firm_filings(F, S):
    """Every filing on the 47 saved pages of Ballard Partners' 2026 filings, in page order, with its source id."""
    out = []
    for sid in sorted((s for s in S if s.startswith('BP-2026-')), key=lambda s: int(s.split('-')[-1])):
        for r in json.loads((F / S[sid]['in_this_folder']).read_text(encoding='utf-8'))['results']:
            out.append((sid, r))
    return out


def one_per_client_quarter(FF):
    """The reports, one per client and quarter: the amendment where there is one; else the one posted last."""
    Q = {}
    for sid, r in sorted(FF, key=lambda x: (x[1]['dt_posted'], x[1]['filing_uuid'])):
        if r['filing_type'] in ('RR', 'RA'):
            continue
        k = (r['client']['id'], r['filing_period'])
        am = r['filing_type'].endswith('A')
        if k not in Q or am or not Q[k][1]['filing_type'].endswith('A'):
            Q[k] = (sid, r)
    return Q


def ents_of(r):
    return [g['name'] for act in r['lobbying_activities'] for g in act['government_entities']]


def lob_ids(r):
    return {str(l['lobbyist']['id']) for act in r['lobbying_activities'] for l in act['lobbyists']}


def term_hits(FF, terms):
    """client name as filed -> (client number, sorted terms matched, filings of the client)."""
    H = {}
    for sid, r in FF:
        c = r['client']['name']
        h = H.setdefault(c, [r['client']['id'], set(), set()])
        h[2].add(r['filing_uuid'])
        for act in r['lobbying_activities']:
            w = (act['description'] or '').lower()
            h[1].update(t for t in terms if t.lower() in w)
    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(F))
    a = ap.parse_args()
    out = Path(a.out)
    S = {r['source_id']: r for r in tsv(F / 'sources.tsv')}
    bad = []
    for sid, r in S.items():
        if r['in_this_folder'].startswith('record/'):
            h = hashlib.sha256((F / r['in_this_folder']).read_bytes()).hexdigest()
            if h != r['sha256_of_the_saved_copy_read']:
                bad.append(sid)
    if bad:
        print('make_record: a saved page differs from its sha256 in sources.tsv:', bad)
        print('make_record: FAIL')
        return 1
    # ---------------------------------------------------------------- Anthropic's filings
    A = []
    for sid in sorted(s for s in S if s.startswith('LA-')):
        for r in json.loads((F / S[sid]['in_this_folder']).read_text(encoding='utf-8'))['results']:
            A.append((sid, r))
    assert len({r['filing_uuid'] for _, r in A}) == len(A)
    # quarterly reports: one per registrant and quarter, the amendment where there is one
    Q = {}
    for sid, r in A:
        t = r['filing_type']
        if t == 'RR' or t == 'RA':
            continue
        q = QUARTER[r['filing_period']]
        key = (r['registrant']['name'], r['filing_year'], q)
        amended = t.endswith('A')
        if key not in Q or (amended and not Q[key][2]):
            Q[key] = (sid, r, amended)
    rep = []
    for (reg, y, q), (sid, r, amended) in sorted(Q.items(), key=lambda x: (x[0][1], x[0][2], x[0][0])):
        ents = sorted({g['name'] for act in r['lobbying_activities'] for g in act['government_entities']})
        n_filed = sum(1 for _, x in A if (x['registrant']['name'], x['filing_year'], QUARTER.get(x['filing_period'])) == (reg, y, q) and x['filing_type'] not in ('RR', 'RA'))
        rep.append([reg, f'{y} {q}', r['filing_uuid'], r['filing_type'], r['dt_posted'][:10], 'yes' if amended else 'no', n_filed,
                    ' | '.join(ents), 'yes' if ODNI in ents else 'no', sid])
    regs = sorted({x[0] for x in rep})
    odni = [x for x in rep if x[8] == 'yes']
    # ---------------------------------------------------------------- Ballard Partners' filings for Anthropic
    B = sorted([(sid, r) for sid, r in A if r['registrant']['name'] == 'BALLARD PARTNERS'], key=lambda x: x[1]['dt_posted'])
    bal = []
    for sid, r in B:
        acts = r['lobbying_activities']
        assert len(acts) == 1
        act = acts[0]
        lob = act['lobbyists']
        name = lambda l: ' '.join(x for x in (l['lobbyist']['first_name'], l['lobbyist'].get('middle_name') or '', l['lobbyist']['last_name']) if x)
        q = QUARTER[r['filing_period']]
        bal.append([r['filing_uuid'], r['filing_type'], r['filing_type_display'], f"{r['filing_year']} {q}", MONTHS[q] + ' ' + str(r['filing_year']),
                    r['dt_posted'][:10], r['client']['name'], r['client']['effective_date'], act['general_issue_code'], act['description'],
                    money(r['income']), ' | '.join(g['name'] for g in act['government_entities']),
                    ' | '.join(name(l) for l in lob), ' | '.join(name(l) for l in lob if l['new']), sid])
    # ---------------------------------------------------------------- the two covered positions drawn
    pos = []
    for sid, r in B:
        for l in r['lobbying_activities'][0]['lobbyists']:
            lid = str(l['lobbyist']['id'])
            if lid in CUT:
                w = l['covered_position']
                d = cut(w, CUT[lid])
                assert pieces_in_order(d, w), (lid, d)
                nm = ' '.join(x for x in (l['lobbyist']['first_name'], l['lobbyist']['last_name']) if x)
                pos.append([lid, nm, r['filing_uuid'], r['filing_type'], r['dt_posted'][:10], 'yes' if l['new'] else 'no', w, d, ' | '.join(CUT[lid]), sid])
    # ---------------------------------------------------------------- the firm's 2026 filings: the clients picked by the fixed terms
    FF = firm_filings(F, S)
    assert len({r['filing_uuid'] for _, r in FF}) == len(FF)
    TERMS = [t['term'] for t in tsv(HERE / 'issue_terms.tsv')]
    H = term_hits(FF, TERMS)
    picked = sorted((c for c in H if H[c][1]), key=lambda c: (-len(H[c][1]), c))
    terms_rows = [[c, H[c][0], len(H[c][1]), ' | '.join(t for t in TERMS if t in H[c][1]), len(H[c][2])] for c in picked]
    chip = []
    for sid, r in FF:
        if r['client']['name'] in picked:
            for act in r['lobbying_activities']:
                chip.append([r['client']['name'], r['filing_uuid'], r['filing_type'], r['filing_type_display'],
                             f"{r['filing_year']} {QUARTER[r['filing_period']]}", r['dt_posted'][:10], act['general_issue_code'],
                             act['description'], ' | '.join(g['name'] for g in act['government_entities']), sid])
    chip.sort(key=lambda x: (picked.index(x[0]), x[5], x[6]))
    # ---------------------------------------------------------------- the firm's side of each count (condition m)
    FQ = one_per_client_quarter(FF)
    fr = []
    for (cid, per), (sid, r) in sorted(FQ.items(), key=lambda x: (x[0][1], x[1][1]['client']['name'])):
        e = ents_of(r)
        li = lob_ids(r)
        n_filed = sum(1 for _, x in FF if (x['client']['id'], x['filing_period']) == (cid, per) and x['filing_type'] not in ('RR', 'RA'))
        fr.append([r['client']['name'], cid, f"{r['filing_year']} {QUARTER[per]}", r['filing_uuid'], r['filing_type'], r['dt_posted'][:10],
                   n_filed, ' | '.join(dict.fromkeys(e))] + ['yes' if b in e else 'no' for _, b in BODIES]
                  + ['yes' if lid in li else 'no' for _, lid, _ in LOBBYISTS] + [sid])
    NB = len(BODIES)
    side = []
    for key, lid, nm in LOBBYISTS:
        named = [x for x in fr if x[8 + NB + [l for _, l, _ in LOBBYISTS].index(lid)] == 'yes']
        other = [x for x in fr if x not in named]
        for j, (bk, b) in enumerate(BODIES):
            side.append([nm, b, sum(x[8 + j] == 'yes' for x in named), len(named), sum(x[8 + j] == 'yes' for x in other), len(other),
                         sum(x[8 + j] == 'yes' for x in fr), len(fr), len({x[1] for x in fr if x[8 + j] == 'yes'})])
    firm = {}
    firm['F.filings'] = (len(FF), "Ballard Partners' filings of 2026 on the 47 saved pages (every filing type)")
    firm['F.client_names'] = (len({r['client']['name'] for _, r in FF}), "client names as filed on the firm's 2026 filings")
    firm['F.client_numbers'] = (len({r['client']['id'] for _, r in FF}), "the register's client numbers on them")
    firm['F.reports'] = (len(fr), 'quarterly reports, one per client and quarter, the amended one where there is one (terminations and no-activity reports included)')
    firm['F.reports_none_listed'] = (sum(1 for x in fr if not x[7]), 'of them, reports that list no house or agency')
    for j, (bk, b) in enumerate(BODIES):
        firm[f'F.reports_{bk}'] = (sum(x[8 + j] == 'yes' for x in fr), f'of the reports, those that list "{b}"')
        firm[f'F.clients_{bk}'] = (len({x[1] for x in fr if x[8 + j] == 'yes'}), f'clients of the reports that list "{b}"')
    odni_other = [x for x in fr if x[8 + 3] == 'yes' and x[3] != (odni[0][2] if odni else '')]
    firm['F.odni_other_clients'] = (len({x[1] for x in odni_other}), 'clients, other than ANTHROPIC, PBC, of the reports that list the Director of National Intelligence')
    firm['F.odni_other_client'] = (odni_other[0][0] if len({x[1] for x in odni_other}) == 1 else '', "that client, as filed, on the firm's 2026 reports")
    firm['F.odni_other_quarters'] = (' | '.join(sorted({x[2] for x in odni_other})), 'the quarters of its reports that list it')
    firm['F.odni_other_name_fox'] = (sum(x[8 + NB] == 'yes' for x in odni_other), 'of those reports, the ones that name AMARYLLIS FOX KENNEDY')
    for key, lid, nm in LOBBYISTS:
        fl = [r for _, r in FF if lid in lob_ids(r)]
        names = {lname(l) for r in fl for act in r['lobbying_activities'] for l in act['lobbyists'] if str(l['lobbyist']['id']) == lid}
        assert names == {nm.title()} or {n.upper() for n in names} == {nm}, names
        firm[f'F.{key}.filings'] = (len(fl), f'filings of the firm in 2026 that name {nm}')
        firm[f'F.{key}.registrations'] = (sum(1 for r in fl if r['filing_type'] in ('RR', 'RA')), 'of them, registrations and their amendments')
        firm[f'F.{key}.clients'] = (len({r['client']['id'] for r in fl}), f'clients of the filings that name {nm}')
        firm[f'F.{key}.first_posted'] = (min(r['dt_posted'] for r in fl)[:10], f'the first of those filings posted')
        firm[f'F.{key}.reports'] = (sum(1 for x in fr if x[8 + NB + [l for _, l, _ in LOBBYISTS].index(lid)] == 'yes'), f'of the reports, those that name {nm}')
    # the same counts with the other choice of filing where a quarter has two and neither is an amendment (the first posted)
    alt = {}
    for sid, r in sorted(FF, key=lambda x: (x[1]['dt_posted'], x[1]['filing_uuid'])):
        if r['filing_type'] in ('RR', 'RA'):
            continue
        k = (r['client']['id'], r['filing_period'])
        if k not in alt or (r['filing_type'].endswith('A') and not alt[k][1]['filing_type'].endswith('A')):
            alt[k] = (sid, r)
    same = all(sum(b in ents_of(r) and (lid in lob_ids(r)) == w for _, r in alt.values())
               == sum(b in ents_of(r) and (lid in lob_ids(r)) == w for _, r in FQ.values())
               for _, b in BODIES for _, lid, _ in LOBBYISTS for w in (True, False))
    firm['F.choice_changes_nothing'] = ('yes' if same else 'no', 'the counts of record/firm_side.tsv are the same when, of two filings for one quarter, the first posted is taken')
    firm['F.terms'] = (len(TERMS), 'terms of build/issue_terms.tsv')
    firm['F.term_clients'] = (len(picked), 'client names whose issue words hold one of them')
    # ---------------------------------------------------------------- the two lists (the published roster's and the second list)
    rows = {r['lobbyist_id']: r for r in tsv(F / 'record' / 'roster_rows.tsv')}
    hits = tsv(F / 'record' / 'roster_hits.tsv')
    G = [(g['group'], re.compile(g['pattern'], re.I)) for g in tsv(HERE / 'second_list.tsv')]
    CAPS = set(tsv(HERE / 'second_list.tsv')[0]['acronyms_only_in_capitals'].split(' '))
    def second(text):
        out = []
        for g, rx in G:
            for m in rx.finditer(text or ''):
                t = m.group(0)
                if t.upper() in CAPS and t != t.upper():
                    continue
                out.append((g, t))
        return out
    words = {}
    for _, r in A:
        for act in r['lobbying_activities']:
            for l in act['lobbyists']:
                w = (l['covered_position'] or '').strip()
                if w:
                    words.setdefault(str(l['lobbyist']['id']), set()).add(w)
    two = []
    for lid in sorted(set(words) | set(rows), key=lambda k: rows[k]['name_as_filed'] if k in rows else k):
        h2 = sorted({(g, t) for w in words.get(lid, ()) for g, t in second(w)})
        on1 = rows.get(lid, {}).get('result') == 'picked'
        on2 = bool(h2)
        if not (on1 or on2):
            continue
        t1 = sorted({h['words_matched'] for h in hits if h['lobbyist_id'] == lid})
        if on1 and on2:
            why = 'on both lists'
        elif on1:
            why = ('picked by the roster\'s list on ' + ', '.join(f'"{t}"' for t in t1)
                   + '; the second list holds no term for it' + (' (the roster draws this lobbyist: no)' if rows[lid]['drawn'] != 'yes' else ''))
        else:
            why = ('picked by the second list on ' + ', '.join(f'"{t}"' for _, t in h2)
                   + '; the roster\'s list does not hold this form (its limits, point 8, name it)')
        two.append([lid, rows[lid]['name_as_filed'], rows[lid]['registrant_as_filed'], 'yes' if on1 else 'no', rows[lid].get('drawn', ''),
                    'yes' if on2 else 'no', ' '.join(sorted({g for g, _ in h2})), ' | '.join(f'{g}: {t}' for g, t in h2), why])
    # ---------------------------------------------------------------- record.tsv
    fox = [p for p in pos if p[0] == '155100']
    ket = [p for p in pos if p[0] == '152173']
    reg_b = [b for b in bal if b[1] == 'RR'][0]
    R = [
        ['A.filings', len(A), 'filings whose client is Anthropic, 2023 to the third quarter of 2026', 'record/lda/LA-*.json'],
        ['A.reports', len(rep), 'quarterly reports filed for Anthropic since 2023, one per registrant and quarter, the amended one where there is one', 'record/reports.tsv'],
        ['A.registrants', len(regs), 'registrants of those reports', 'record/reports.tsv'],
        ['A.reports_odni', len(odni), 'of them, reports that list "' + ODNI + '"', 'record/reports.tsv'],
        ['A.odni_filing', odni[0][2] if len(odni) == 1 else '', 'the one report that lists it', 'record/reports.tsv'],
    ] + [[f'A.reports_{k}', sum(1 for x in rep if b in x[7].split(' | ')), f'of them, reports that list "{b}"', 'record/reports.tsv'] for k, b in BODIES if k != 'ODNI'] + [
        ['B.filings', len(bal), 'Ballard Partners\' filings for Anthropic: the registration and three quarterly reports', 'record/ballard_anthropic.tsv'],
        ['B.effective', reg_b[7], 'the client\'s effective date on the registration', 'record/ballard_anthropic.tsv'],
        ['B.posted', reg_b[5], 'the day the registration was posted', 'record/ballard_anthropic.tsv'],
        ['K.filings', len(ket), 'Ballard Partners\' filings for Anthropic that name MICAH KETCHEL', 'record/positions.tsv'],
        ['X.fox_new', fox[0][5] if len(fox) == 1 else '', 'AMARYLLIS FOX KENNEDY marked new on the report for July to September 2026', 'record/positions.tsv'],
        ['L.both', sum(1 for t in two if t[3] == 'yes' and t[5] == 'yes'), 'lobbyists on both lists', 'record/two_lists.tsv'],
        ['L.roster_only', sum(1 for t in two if t[3] == 'yes' and t[5] == 'no'), 'lobbyists on the roster\'s list only', 'record/two_lists.tsv'],
        ['L.second_only', sum(1 for t in two if t[3] == 'no' and t[5] == 'yes'), 'lobbyists on the second list only', 'record/two_lists.tsv'],
    ] + [[k, v, w, 'record/firm_reports.tsv' if k.startswith('F.reports') or k.startswith('F.clients') or k.startswith('F.odni') or k.endswith('.reports') or k == 'F.choice_changes_nothing'
          else 'record/issue_terms.tsv' if k.startswith('F.term') else 'record/lda/BP-2026-*.json'] for k, (v, w) in firm.items()]
    (out / 'record').mkdir(parents=True, exist_ok=True)
    W = {
        'record/reports.tsv': (['registrant_as_filed', 'quarter', 'filing_uuid', 'filing_type', 'posted_day', 'amendment_used', 'reports_filed_for_this_quarter', 'houses_and_agencies_listed', 'lists_odni', 'source_id'], rep),
        'record/ballard_anthropic.tsv': (['filing_uuid', 'filing_type', 'filing_type_as_printed', 'quarter', 'months', 'posted_day', 'client_as_filed', 'client_effective_date', 'general_issue_code', 'issue_words_as_filed', 'income_as_filed', 'houses_and_agencies_listed', 'lobbyists', 'lobbyists_marked_new', 'source_id'], bal),
        'record/positions.tsv': (['lobbyist_id', 'name_as_filed', 'filing_uuid', 'filing_type', 'posted_day', 'marked_new', 'covered_position_as_filed', 'drawn_cut', 'parts_kept_holding', 'source_id'], pos),
        'record/issue_terms.tsv': (['client_as_filed', 'client_number', 'terms_matched', 'which_terms', 'filings_of_the_client_2026'], terms_rows),
        'record/firm_reports.tsv': (['client_as_filed', 'client_number', 'quarter', 'filing_uuid', 'filing_type', 'posted_day', 'filings_for_this_client_and_quarter',
                                     'houses_and_agencies_listed'] + ['lists_' + k for k, _ in BODIES] + ['names_' + k for k, _, _ in LOBBYISTS] + ['source_id'], fr),
        'record/firm_side.tsv': (['lobbyist', 'house_or_agency', 'reports_naming_the_lobbyist_that_list_it', 'reports_naming_the_lobbyist',
                                  'other_reports_that_list_it', 'other_reports', 'all_reports_that_list_it', 'all_reports', 'clients_of_the_reports_that_list_it'], side),
        'record/chip_clients.tsv': (['client_as_filed', 'filing_uuid', 'filing_type', 'filing_type_as_printed', 'quarter', 'posted_day', 'general_issue_code', 'issue_words_as_filed', 'houses_and_agencies_listed', 'source_id'], chip),
        'record/two_lists.tsv': (['lobbyist_id', 'name_as_filed', 'registrant_as_filed', 'on_the_roster_list', 'drawn_on_the_roster', 'on_the_second_list', 'second_list_groups', 'second_list_terms', 'reason'], two),
        'record.tsv': (['id', 'value', 'what', 'source'], R),
    }
    # every row names the files it was read from by their sha256 (the saved lda.gov pages of record/lda/, and for record/two_lists.tsv
    # also the roster's two tables), joined by " | " where a row was counted from more than one
    sha = {sid: S[sid]['sha256_of_the_saved_copy_read'] for sid in S}
    LA = sorted((s for s in S if s.startswith('LA-')), key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r'([0-9]+)', s)])
    BP = sorted((s for s in S if s.startswith('BP-2026-')), key=lambda s: int(s.rsplit('-', 1)[1]))
    joined = lambda sids: ' | '.join(sha[s] for s in sids)
    by_client = {}
    for sid, r in FF:
        by_client.setdefault(r['client']['name'], set()).add(sid)
    roster = [hashlib.sha256((F / 'record' / f).read_bytes()).hexdigest() for f in ('roster_rows.tsv', 'roster_hits.tsv')]
    la_of = {}
    for sid, r in A:
        for act in r['lobbying_activities']:
            for l in act['lobbyists']:
                la_of.setdefault(str(l['lobbyist']['id']), set()).add(sid)
    fr_pages = sorted({x[-1] for x in fr}, key=BP.index)
    src_of_table = {'record/lda/LA-*.json': LA, 'record/lda/BP-2026-*.json': BP, 'record/firm_reports.tsv': fr_pages,
                    'record/reports.tsv': sorted({x[-1] for x in rep}, key=LA.index), 'record/ballard_anthropic.tsv': sorted({x[-1] for x in bal}, key=LA.index),
                    'record/positions.tsv': sorted({x[-1] for x in pos}, key=LA.index),
                    'record/issue_terms.tsv': sorted({s for c in picked for s in by_client[c]}, key=BP.index)}
    for p, (h, rr) in W.items():
        h.append('read_from_sha256')
        for x in rr:
            if 'source_id' in h[:-1]:
                x.append(sha[x[h.index('source_id')]])
            elif p == 'record/issue_terms.tsv':
                x.append(joined(sorted(by_client[x[0]], key=BP.index)))
            elif p == 'record/firm_side.tsv':
                x.append(joined(fr_pages))
            elif p == 'record/two_lists.tsv':
                x.append(' | '.join(roster + [sha[s] for s in sorted(la_of.get(x[0], ()), key=LA.index)]))
            elif p == 'record.tsv' and x[3] == 'record/two_lists.tsv':
                x.append(' | '.join(dict.fromkeys(v for t in two for v in t[-1].split(' | '))))
            elif p == 'record.tsv':
                x.append(joined(src_of_table[x[3]]))
            assert len(x) == len(h) and all(len(v) == 64 for v in x[-1].split(' | ')), (p, x[:2])
        (out / p).write_text(table(h, rr), encoding='utf-8')
    # ---------------------------------------------------------------- quotes.tsv: the filed words drawn, and the quotations of the two pages
    qs = []
    for p in pos:
        qs.append([f'POS.{p[0]}.{p[2][:8]}', p[6], p[9], f'covered position of lobbyist {p[0]} ({p[1]}), filing {p[2]} posted {p[4]}', 'filing'])
    for b in bal:
        qs.append([f'ISS.{b[0][:8]}', b[9], b[14], f'issue words, filing {b[0]} posted {b[5]}', 'filing'])
        for e in b[11].split(' | ') if b[11] else []:
            qs.append([f'ENT.{b[0][:8]}.{e[:12]}', e, b[14], f'house or agency listed, filing {b[0]} posted {b[5]}', 'filing'])
    seen = set()
    for c in chip:
        k = (c[0], c[7])
        if k in seen:
            continue
        seen.add(k)
        qs.append([f'CHIP.{c[1][:8]}.{c[6]}', c[7], c[9], f'issue words of {c[0]}, filing {c[1]} posted {c[5]}', 'filing'])
    for r in tsv(HERE / 'page_quotes.tsv'):
        qs.append([r['quote_id'], r['quotation'], r['source_id'], r['place_in_the_source'], r['kind']])
    for x in qs:
        x.append(sha[x[2]])
    (out / 'quotes.tsv').write_text(table(['quote_id', 'quotation', 'source_id', 'place_in_the_source', 'kind', 'read_from_sha256'], qs), encoding='utf-8')
    print(f'make_record: {len(A)} filings for Anthropic; {len(rep)} quarterly reports of {len(regs)} registrants; {len(odni)} list ODNI; '
          f'{len(bal)} Ballard filings; {len(pos)} covered positions; {len(chip)} activities of the {len(picked)} clients picked by the terms; the firm: {len(FF)} filings, {len(fr)} reports; {len(two)} lobbyists on the two lists; {len(qs)} quotations')
    print('make_record: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
