"""Recounts every number of record/ from the tables it comes from and compares: the chambers' lines from data/members/members.tsv with
the listed changes of record/roster_changes.tsv; both directions from data/money/member_totals.tsv (column anthropic_employee_all) and
the sponsors of record/bills_named.tsv; the near group from record/ai_titled_bills.tsv (its sponsors in the study apart), each of its
rows tested against the rule of the class; the other channels of each sponsor drawn with $0 (record/other_channels.tsv) from
data/money/member_totals.tsv (columns anthropic_pac and anthropic_lobbyist); each named member's gifts by kind of committee
(record/by_kind.tsv) from data/money/frozen_employee_gifts.tsv (column kind). Then plants a fault in each kind of table, each of which
must be refused.
With --by-kind <file> it only writes the table of gifts by kind of committee that it counts, and stops (record/by_kind.tsv is that
table; the run without --by-kind compares it).
Usage: python3 -I -B build/make_record.py [--repo <the repository's root>] [--by-kind <file>]   Prints a last line PASS or FAIL.
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


CLASS = re.compile(r"(?i)artificial intelligence|\bA\.I\.(?=\s|$|,)|\bAI\b")
NOT_AI = re.compile(r"(?i)\bAI/AN\b")  # AI/AN (American Indian and Alaska Native) is not the letters AI
KINDS = ('campaign committee', 'joint fundraising committee', 'leadership PAC')


def in_class(title):
    return bool(CLASS.search(NOT_AI.sub(' ', title)))


def by_kind(repo, directions):
    lines = {}
    for r in tsv((repo / 'data/money/frozen_employee_gifts.tsv').read_text()):
        k = lines.setdefault(r['bioguide'], {x: 0.0 for x in KINDS})
        k[r['kind']] = k.get(r['kind'], 0.0) + float(r['usd'])
    seen, out = set(), []
    for r in directions:
        if r['bioguide'] in seen:
            continue
        seen.add(r['bioguide'])
        k = lines.get(r['bioguide'], {x: 0.0 for x in KINDS})
        out.append(dict(bioguide=r['bioguide'], name=r['name'], chamber=r['chamber'], figure=r['figure'],
                        **{x.replace(' ', '_'): f'{k.get(x, 0.0):.2f}' for x in KINDS}, sum_of_lines=f'{sum(k.values()):.2f}'))
    return out


def table(rows):
    h = list(rows[0])
    return '\t'.join(h) + '\n' + ''.join('\t'.join(r[c] for c in h) + '\n' for r in rows)


def count(repo, rec):
    mem = {r['bioguide']: dict(r) for r in tsv((repo / 'data/members/members.tsv').read_text())}
    fig = {r['bioguide']: float(r['anthropic_employee_all']) for r in tsv((repo / 'data/money/member_totals.tsv').read_text())}
    for c in tsv(rec['roster_changes.tsv']):
        if c['change'] == 'moved_to_senate':
            mem[c['bioguide']]['chamber'] = 'Senate'
        else:
            mem.pop(c['bioguide'], None)
    f = lambda b: fig.get(b, 0.0)
    out = {}
    named = tsv(rec['bills_named.tsv'])
    sp = {}
    for r in named:
        sp.setdefault(r['sponsor_bioguide'], r['chamber'])
    for ch in ('House', 'Senate'):
        R = sorted((b for b, m in mem.items() if m['chamber'] == ch), key=lambda b: -f(b))
        out[f'{ch} line'] = f"{sum(1 for b in R if f(b) > 0)} of {len(R)}"
        out[f'{ch} ten largest'] = '; '.join(R[:10])
        out[f'{ch} ten largest who sponsor'] = str(sum(1 for b in R[:10] if b in sp))
        S = [b for b, c in sp.items() if c == ch]
        out[f'{ch} sponsors with a gift'] = f"{sum(1 for b in S if f(b) > 0)} of {len(S)}"
        ai = [r for r in tsv(rec['ai_titled_bills.tsv']) if r['chamber'] == ch]
        s = {r['sponsor_bioguide'] for r in ai}
        out[f'{ch} near group'] = f"{sum(1 for b in s if f(b) > 0)} of {len(s)}"
        s2 = {r['sponsor_bioguide'] for r in ai if r['sponsor_has_a_figure_in_the_study'] == 'yes'}
        if any(b not in fig for b in s2) or any(b in fig for b in s - s2):
            out[f'{ch} near group in the study'] = 'the column sponsor_has_a_figure_in_the_study differs from member_totals.tsv'
        else:
            out[f'{ch} near group in the study'] = f"{sum(1 for b in s2 if f(b) > 0)} of {len(s2)}"
    ai = tsv(rec['ai_titled_bills.tsv'])
    s = {r['sponsor_bioguide'] for r in ai}
    out['near group'] = f"{sum(1 for b in s if f(b) > 0)} of {len(s)} sponsors of {len(ai)} bills"
    out['near group in the study'] = str(sum(1 for b in s if b in fig))
    out['near group rows outside the rule'] = '; '.join(r['bill'] for r in ai if not (in_class(r['title']) or in_class(r['official_title']))) or 'none'
    mt = {r['bioguide']: r for r in tsv((repo / 'data/money/member_totals.tsv').read_text())}
    d = tsv(rec['directions.tsv'])
    out['other channels of the sponsors drawn with $0'] = '; '.join(
        f"{r['bioguide']} {mt[r['bioguide']]['anthropic_pac']} {mt[r['bioguide']]['anthropic_lobbyist']}" for r in d
        if r['panel'].startswith('2') and float(r['figure']) == 0)
    out['gifts by kind of committee'] = table(by_kind(repo, d))
    out['figures equal to the sum of their lines'] = str(sum(1 for r in by_kind(repo, d) if abs(float(r['figure']) - float(r['sum_of_lines'])) < 0.005))
    return out


def stated(rec):
    out = {}
    ch = {r['chamber']: r for r in tsv(rec['chambers.tsv'])}
    d = tsv(rec['directions.tsv'])
    c = {r['what']: r['value'] for r in tsv(rec['control_counts.tsv'])}
    for k in ('House', 'Senate'):
        out[f'{k} line'] = f"{ch[k]['with_any_gift']} of {ch[k]['members']}"
        top = [r for r in d if r['chamber'] == k and r['panel'].startswith('1')]
        out[f'{k} ten largest'] = '; '.join(r['bioguide'] for r in top)
        out[f'{k} ten largest who sponsor'] = str(sum(1 for r in top if r['sponsors_named_bill'] == 'yes'))
        S = [r for r in d if r['chamber'] == k and r['panel'].startswith('2')]
        out[f'{k} sponsors with a gift'] = f"{sum(1 for r in S if r['with_gift'] == 'yes')} of {len(S)}"
        out[f'{k} near group'] = f"{c[k + ' sponsors with a gift']} of {c[k + ' sponsors']}"
        out[f'{k} near group in the study'] = f"{c[k + ' sponsors in the study with a gift']} of {c[k + ' sponsors in the study']}"
    out['near group'] = f"{c['sponsors with a gift']} of {c['sponsors']} sponsors of {c['bills']} bills"
    out['near group in the study'] = c['sponsors in the study']
    out['near group rows outside the rule'] = 'none'
    out['other channels of the sponsors drawn with $0'] = '; '.join(f"{r['bioguide']} {r['anthropic_pac']} {r['anthropic_lobbyist']}" for r in tsv(rec['other_channels.tsv']))
    out['gifts by kind of committee'] = rec['by_kind.tsv']
    out['figures equal to the sum of their lines'] = str(sum(1 for r in tsv(rec['by_kind.tsv'])))
    return out


def compare(repo, rec):
    a, b = count(repo, rec), stated(rec)
    return [f'{k}: counted {a[k]!r}, the record says {b[k]!r}' for k in a if a[k] != b.get(k)], a


PLANTS = [('a member moved off the roster', 'chambers.tsv', '\t149\t', '\t150\t'),
          ('a sponsor changed', 'bills_named.tsv', 'G000558', 'A000055'),
          ('a bill added to the near group', 'ai_titled_bills.tsv', None, None),
          ('a sponsor taken out of the study', 'control_counts.tsv', 'House sponsors in the study\t101', 'House sponsors in the study\t102'),
          ('a bill titled AI/AN put back in the near group', 'ai_titled_bills.tsv', 'AIAN', None),
          ('a $0 tile given no other channel', 'other_channels.tsv', '1500.00', '0.00'),
          ('a figure by kind moved', 'by_kind.tsv', '\t200000.00\t', '\t200001.00\t')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=str(HERE.parent.parent))
    ap.add_argument('--by-kind')
    a = ap.parse_args()
    repo = Path(a.repo)
    if a.by_kind:
        Path(a.by_kind).write_text(table(by_kind(repo, tsv((HERE / 'record' / 'directions.tsv').read_text()))))
        print(f'make_record: the table of gifts by kind of committee written to {a.by_kind}')
        return
    rec = {p.name: p.read_text() for p in (HERE / 'record').glob('*.tsv')}
    bad, a = compare(repo, rec)
    for k, v in a.items():
        print(f'  {k}: {v}' if '\n' not in v else f'  {k}: {v.count(chr(10)) - 1} rows')
    print(f'make_record: {len(a)} numbers recounted from the tables; {len(bad)} differ from record/')
    for x in bad:
        print('  DIFFERS', x)
    caught = 0
    for name, f, old, new in PLANTS:
        r = dict(rec)
        if old == 'AIAN':
            r[f] = r[f] + 'H.R. 8048\tAI/AN CAPTA\tTo amend the Child Abuse Prevention and Treatment Act\tHouse\tRep. Grijalva, Adelita S. [D-AZ-7]\tyes\tG000606\n'
        elif old is None:
            lines = r[f].rstrip('\n').split('\n')
            first = lines[1].split('\t')
            first[-1] = 'L000582' if first[-1] != 'L000582' else 'G000558'
            r[f] = r[f] + 'hr0\t' + '\t'.join(first[1:]) + '\n'
        else:
            r[f] = r[f].replace(old, new, 1)
        pb, _ = compare(repo, r)
        ok = len(pb) > len(bad)
        caught += ok
        print(f"  planted fault, {name}: {'refused' if ok else 'NOT REFUSED'}")
    good = not bad and caught == len(PLANTS)
    print('PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
