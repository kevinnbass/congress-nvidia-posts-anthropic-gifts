"""Counts the rows of record.tsv again from the tables of record/; tests the texts of elements.tsv against those counts; every quotation of
three words or more printed in elements.tsv, claims.tsv and LIMITS.md against quotes.tsv; the sources cited against sources.tsv; the words
of every file here (no word of motive, of order in time between a gift and the bill, or a gift said to come from the company); the line of
LIMITS.md on Nvidia against the two rows of record/member_totals_rows.tsv; figure.html's texts against elements.tsv; figure.png's size; and plants faults, each of which must be refused.
Usage: python3 -I -B build/check.py   (reads only; last line PASS or FAIL)"""
import datetime
import re
import struct
import sys
from html import unescape
from pathlib import Path

F = Path(__file__).resolve().parent.parent
REFUSED = ['targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'coordinated', 'concerted', 'organised', 'orchestrated', 'directed',
           'bundled', 'in lockstep', 'on cue', 'from anthropic', 'anthropic gave', 'anthropic employees']
OWN = {'check.py', 'check_claims.py'}


def tsv(s):
    ls = s.rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def load():
    d = {str(p.relative_to(F)): p.read_text(encoding='utf-8') for p in sorted(F.rglob('*')) if p.suffix in ('.tsv', '.md', '.py') and '__pycache__' not in str(p)}
    d['figure.html'] = re.sub(r'<style>.*?</style>', '', (F / 'figure.html').read_text(encoding='utf-8'), flags=re.S)
    b = (F / 'figure.png').read_bytes()
    d['size'] = struct.unpack('>II', b[16:24])
    return d


def counts(d):
    G, T, H = tsv(d['record/gift_lines.tsv']), tsv(d['record/member_totals_rows.tsv']), tsv(d['record/house_members_dec7.tsv'])
    v, o = [float(r['anthropic_employee_all']) for r in H], {}
    for k, b in (('MOOL', 'M001194'), ('GOTT', 'G000583')):
        g = [r for r in G if r['bioguide'] == b]
        t = [r for r in T if r['bioguide'] == b][0]
        x = sum(float(r['usd']) for r in g)
        dates = sorted(r['date'] for r in g)
        o.update({f'{k}.fig': f'{x:.2f}', f'{k}.people': str(len({r['name_as_filed'] for r in g})), f'{k}.gifts': str(len(g)), f'{k}.first': dates[0], f'{k}.last': dates[-1],
                  f'{k}.place': str(1 + sum(y > x for y in v)), f'{k}.ties': str(v.count(x)), f'{k}.pac': t['anthropic_pac'], f'{k}.lob': t['anthropic_lobbyist'],
                  f'{k}.total_row': t['anthropic_employee_all'], f'{k}.house_row': [r['anthropic_employee_all'] for r in H if r['bioguide'] == b][0]})
        for kind, s in (('campaign committee', 'cc'), ('leadership PAC', 'lp')):
            o[f'{k}.{s}'] = f'{sum(float(r["usd"]) for r in g if r["kind"] == kind):.2f}'
        o[f'{k}.2026'] = f'{sum(float(r["usd"]) for r in g if r["date"] >= "2026"):.2f}'
        o[f'{k}.days'] = str((datetime.date.fromisoformat(dates[-1]) - datetime.date.fromisoformat(dates[0])).days + 1)
    o['HOUSE.n'], o['HOUSE.with'], o['HOUSE.10k'] = str(len(v)), str(sum(y > 0 for y in v)), str(sum(y >= 10000 for y in v))
    b, n = tsv(d['record/bill_hr5885.tsv'])[0], tsv(d['record/namings_hr5885.tsv'])
    o['GAIN.bill'], o['GAIN.day'] = b['bill'], b['introduced']
    o['GAIN.quarter'] = ' '.join(sorted({r['quarter'] for r in n if r['filer_as_filed'] == 'ANTHROPIC' and r['how_named'] == 'by number'}))
    o['GAIN.clients'] = str(len({r['counted_as'] for r in tsv(d['record/clients_hr5885.tsv'])}))
    o['sponsor'] = b['sponsor_bioguide']
    T = {r['bioguide']: r for r in T}
    o['nvidia'] = (T['M001194']['nvidia_employee_all'], T['G000583']['nvidia_employee_all'], T['M001194']['nvidia_lobbyist_since_2025'],
                   T['G000583']['nvidia_lobbyist_since_2025'])
    o['columns'] = [c for c in tsv(d['record/member_totals_rows.tsv'])[0] if c not in ('bioguide', 'member_key', 'anthropic_any_channel')]
    return o


def usd(x):
    return f'${float(x):,.0f}'


def day(s, year=True):
    y, m, dd = s.split('-')
    return ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(m) - 1] + f' {int(dd)}' + (f', {y}' if year else '')


def test(d):
    X, n = [], {}
    o = counts(d)
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    c = [k for k in R if k in o]
    n['recount'] = len(c) + 5
    X += [('recount', f'{k}: {R[k]} in record.tsv, {o[k]} counted') for k in c if R[k] != o[k]]
    for k in ('MOOL', 'GOTT'):
        if not float(o[k + '.fig']) == float(o[k + '.total_row']) == float(o[k + '.house_row']):
            X.append(('recount', f'{k}: the three tables differ'))
    if o['sponsor'] != 'M001194':
        X.append(('recount', 'sponsor of H.R. 5885'))
    E = {e['element_id']: e for e in tsv(d['elements.tsv'])}
    first = day(o['GOTT.first'], False)
    want = {'m1.fig': usd(o['MOOL.fig']), 'm2.fig': usd(o['GOTT.fig']),
            'm1.who': f"from {o['MOOL.people']} people who list Anthropic as their employer", 'm2.who': f"from {o['GOTT.people']} people who list Anthropic as their employer",
            'm1.when': f"{o['MOOL.gifts']} gifts, {day(o['MOOL.first'])} to {day(o['MOOL.last'])}", 'm2.when': f"{o['GOTT.gifts']} gifts, {first} to {day(o['GOTT.last'])}",
            'm1.where': f"All to the campaign committee, Moolenaar for Congress; {usd(o['MOOL.2026'])} of it dated 2026" if o['MOOL.cc'] == o['MOOL.fig'] else '?',
            'm2.where': f"{usd(o['GOTT.cc'])} to the campaign committee, Josh for Jersey; {usd(o['GOTT.lp'])} to the leadership PAC, Jersey Values PAC (lighter blocks)",
            'm1.rank': f"{o['MOOL.place']}th of {o['HOUSE.n']} House members" if o['MOOL.ties'] == '1' else '?',
            'm2.rank': f"Tied {o['GOTT.place']}th of {o['HOUSE.n']} House members" if o['GOTT.ties'] == '3' else '?',
            'm1.none': "AnthroPAC: none on file. Anthropic's lobbyists: none on file." if {o['MOOL.pac'], o['MOOL.lob']} == {'0.00'} else '?',
            'm2.none': "AnthroPAC: none on file. Anthropic's lobbyists: none on file." if {o['GOTT.pac'], o['GOTT.lob']} == {'0.00'} else '?',
            'm1.r1': f"Sponsors {o['GAIN.bill']}, the GAIN AI Act of 2025, introduced {day(o['GAIN.day'])}",
            'm1.r2': f"Anthropic's own lobbying report for {o['GAIN.quarter']} names it by number. Reports for {o['GAIN.clients']} lobbying clients name it, Anthropic among them.",
            'ch.1': f"{o['HOUSE.with']} of {o['HOUSE.n']} House members as listed Dec. 7 received such a gift, {o['HOUSE.10k']} of them $10,000 or more. The gifts went to the members, not to a bill."}
    n['strings'] = len(want) + len(E)
    # the line of LIMITS.md on Nvidia, against the two rows of record/member_totals_rows.tsv
    nv = "This repository's table also counts Nvidia. People who list Nvidia as their employer gave neither member a gift; lobbyists named on Nvidia's filings gave John Moolenaar $2,625 since 2025. Gifts from people at other AI companies were not counted."
    me, ge, ml, gl = o['nvidia']
    n['limits'] = 4
    if nv not in d['LIMITS.md']:
        X.append(('limits', 'the line on Nvidia is not in LIMITS.md'))
    if not float(me) == float(ge) == 0:
        X.append(('limits', f'gifts from people who list Nvidia: {me}, {ge}'))
    if usd(ml) != '$2,625' or float(gl) != 0:
        X.append(('limits', f"gifts from Nvidia's lobbyists since 2025: {ml}, {gl}"))
    if any(not c.startswith(('anthropic_', 'nvidia_')) for c in o['columns']):
        X.append(('limits', 'the table counts another company'))
    X += [('strings', f'{k}: drawn {E[k]["text"]!r}, the tables give {w!r}') for k, w in want.items() if E[k]['text'] != w]
    ids = set(R) | {s['source_id'] for s in tsv(d['sources.tsv'])}
    X += [('strings', f'{k}: rests on {i}') for k, e in E.items() for i in e['rests_on'].split('; ') if i != '-' and i not in ids]
    # quotations
    Q = tsv(d['quotes.tsv'])
    P = [(k, e['text']) for k, e in E.items()] + [('claim ' + r['n'], r['sentence']) for r in tsv(d['claims.tsv'])] + [('LIMITS.md', d['LIMITS.md'])]
    spans = [(k, q.strip(' .,;')) for k, s in P for q in re.findall(r'"([^"\n]*)"', s) if len(q.split()) >= 3]
    n['quotes'] = len(spans)
    X += [('quotes', f'{k}: {q[:60]}') for k, q in spans if not any(q in r['quotation'] for r in Q)]
    S = {s['source_id'] for s in tsv(d['sources.tsv'])}
    X += [('quotes', f'source {r["source_id"]}') for r in Q if r['source_id'] not in S]
    # words
    files = [k for k in d if k != 'size' and 'fonts' not in k and Path(k).name not in OWN]
    n['words'] = len(files)
    for k in files:
        for w in REFUSED:
            if re.search(r'(?i)(?<![a-z])' + w + r'(?![a-z])', d[k]):
                X.append(('words', f'{k}: {w}'))
    # the picture
    drawn = {m.group(1): unescape(re.sub(r'<[^>]+>', '', m.group(2))) for m in re.finditer(r'<div class="t [^>]*data-el="([^"]+)"[^>]*>(.*?)</div>', d['figure.html'], re.S)}
    n['figure'] = len(E) + 1
    X += [('figure', f'{k}: {drawn.get(k)!r}') for k in E if drawn.get(k) != E[k]['text']]
    if d['size'] != (3000, 3000):
        X.append(('figure', f'size {d["size"]}'))
    return n, X


def sub(d, k, a, b):
    if a not in d[k]:
        raise SystemExit(f'planted fault could not be placed: {k}: {a[:40]}')
    return dict(d, **{k: d[k].replace(a, b, 1)})


def cell(d, b, c, v):
    k = 'record/member_totals_rows.tsv'
    ls = d[k].split('\n')
    h = ls[0].split('\t')
    for i, x in enumerate(ls):
        r = x.split('\t')
        if r[0] == b:
            r[h.index(c)] = v
            ls[i] = '\t'.join(r)
    return dict(d, **{k: '\n'.join(ls)})


PLANTS = [('recount', 'a gift doubled', lambda d: sub(d, 'record/gift_lines.tsv', '\t7000.0\t', '\t14000.0\t')),
          ('recount', 'a member moved above', lambda d: sub(d, 'record/house_members_dec7.tsv', '\t0.00\n', '\t99000.00\n')),
          ('recount', 'a date moved', lambda d: sub(d, 'record/gift_lines.tsv', '2026-10-14', '2026-11-14')),
          ('recount', 'a sponsor changed', lambda d: sub(d, 'record/bill_hr5885.tsv', 'M001194', 'M000001')),
          ('strings', 'a figure drawn wrong', lambda d: sub(d, 'elements.tsv', '$24,000', '$29,000')),
          ('strings', 'a place drawn wrong', lambda d: sub(d, 'elements.tsv', '50th of', '5th of')),
          ('limits', "a gift from Nvidia's lobbyists changed", lambda d: sub(d, 'record/member_totals_rows.tsv', '\t2625.00\t', '\t2725.00\t')),
          ('limits', 'a gift from a person who lists Nvidia', lambda d: cell(d, 'G000583', 'nvidia_employee_all', '500.00')),
          ('limits', 'another company counted', lambda d: sub(d, 'record/member_totals_rows.tsv', 'anthropic_employee_replay_all', 'openai_employee_replay_all')),
          ('strings', 'a PAC gift', lambda d: sub(d, 'record/member_totals_rows.tsv', '\t0.00\t', '\t5000.00\t')),
          ('strings', 'a rest that is no row', lambda d: sub(d, 'elements.tsv', 'BILL.day', 'BILL.night')),
          ('quotes', 'a quotation changed', lambda d: sub(d, 'elements.tsv', 'need to know who is using it', 'must know who is using it')),
          ('quotes', 'a quotation changed in the texts', lambda d: sub(d, 'claims.tsv', 'exert pricing pressure', 'exert real pressure')),
          ('words', 'a word of motive', lambda d: sub(d, 'LIMITS.md', '\n', ' It was rewarded.\n')),
          ('words', 'a gift said to come from the company', lambda d: sub(d, 'LIMITS.md', '\n', ' A gift from Anthropic.\n')),
          ('figure', 'a text of the page changed', lambda d: sub(d, 'figure.html', 'John Moolenaar</div>', 'John Moolenar</div>')),
          ('figure', 'the size', lambda d: dict(d, size=(1500, 1500)))]


def main():
    d = load()
    n, X = test(d)
    for k in n:
        print(f'{k}: {n[k]} items, {sum(a == k for a, _ in X)} faults')
    for x in X:
        print('  FAULT', *x)
    ok = 0
    for k, what, f in PLANTS:
        try:
            hit = any(a == k for a, _ in test(f(d))[1])
        except (IndexError, KeyError):
            hit = True
        ok += hit
        if not hit:
            print('  PLANTED FAULT NOT REFUSED:', what)
    print(f'planted faults: {ok} of {len(PLANTS)} refused, each by its own test')
    good = not X and ok == len(PLANTS)
    print('check:', 'PASS' if good else 'FAIL')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
