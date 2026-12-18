"""The figures LIMITS.md prints, made from the tables under record/. Usage: python3 -I -B build/limits_figures.py  -> record/limits_figures.tsv
(key, value, how). Nothing is typed: each value is counted here."""
import csv, math
from pathlib import Path

E = Path(__file__).resolve().parent.parent
tsv = lambda p: list(csv.DictReader(open(E / p, encoding='utf-8', newline=''), delimiter='\t'))
F = lambda r, k: float(r[k] or 0)
usd = lambda v: f'${v:,.2f}'
WORD = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
OUT = []
def put(k, v, how):
    OUT.append((k, str(v), how)); return v


def fisher(a, b, c, d):
    """two-sided Fisher exact test of the table [[a, b], [c, d]]"""
    n1, n2, k, n = a + b, c + d, a + c, a + b + c + d
    p = lambda x: math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n, k)
    p0 = p(a)
    return sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-7))


T = tsv('record/hearing_ties.tsv')
SPK = [r for r in T if r['spoke'] == 'yes']
S = tsv('record/senators_corrected.tsv'); assert len(S) == 100
keys = {r['member_key'] for r in T}
rest = [r for r in S if r['member_key'] not in keys]
com = [r for r in S if r['member_key'] in keys]
anyl = lambda r: any(F(r, k) > 0 for k in ('employees_usd', 'pac_usd', 'lobbyists_usd'))
ra, ca = sum(map(anyl, rest)), sum(map(anyl, com))
put('rest_any', ra, 'record/senators_corrected.tsv: senators not on the committee with any of the three lines above zero')
put('rest_n', len(rest), 'record/senators_corrected.tsv: senators not on the committee')
put('rest_any_pct', f'{100 * ra / len(rest):.1f}%', 'rest_any / rest_n')
put('com_any', ca, 'record/senators_corrected.tsv: the committee')
put('com_n', len(com), 'record/senators_corrected.tsv: the committee')
put('com_any_pct', f'{100 * ca / len(com):.1f}%', 'com_any / com_n')
put('p_any', f'{fisher(ca, len(com) - ca, ra, len(rest) - ra):.3f}', 'Fisher exact test, two-sided, the committee beside the other senators')
re_, ce = sum(F(r, 'employees_usd') > 0 for r in rest), sum(F(r, 'employees_usd') > 0 for r in com)
put('rest_emp', re_, 'record/senators_corrected.tsv: employees_usd above zero, not on the committee')
put('rest_emp_pct', f'{100 * re_ / len(rest):.1f}%', 'rest_emp / rest_n')
put('com_emp', ce, 'record/senators_corrected.tsv: employees_usd above zero, the committee')
put('com_emp_pct', f'{100 * ce / len(com):.1f}%', 'com_emp / com_n')
put('p_emp', f'{fisher(ce, len(com) - ce, re_, len(rest) - re_):.3f}', 'Fisher exact test, two-sided, employees line')

L = ('employees_usd', 'anthropac_usd', 'lobbyist_usd')
ANY = [r for r in SPK if any(F(r, k) > 0 for k in L)]
lob_only = [r for r in ANY if F(r, 'lobbyist_usd') > 0 and F(r, 'employees_usd') == 0 and F(r, 'anthropac_usd') == 0]
put('lob_only_n', WORD[len(lob_only)], 'record/hearing_ties.tsv: of those with a line, only lobbyist_usd above zero')
put('lob_only_gifts', ','.join(r['lobbyist_gifts'] for r in lob_only), 'record/hearing_ties.tsv lobbyist_gifts of each')
put('lob_only_list', '; '.join(f"{r['senator']} {usd(F(r, 'lobbyist_usd'))}" for r in lob_only), 'record/hearing_ties.tsv')
noemp = [r for r in ANY if F(r, 'employees_usd') == 0]
put('no_emp_n', WORD[len(noemp)], 'record/hearing_ties.tsv: of those with a line, employees_usd zero')
put('no_emp_names', ', '.join(r['senator'] for r in noemp), 'record/hearing_ties.tsv')
small = sorted(ANY, key=lambda r: sum(F(r, k) for k in L))[:4]
put('smallest4', '; '.join(f"{r['senator']} {usd(sum(F(r, k) for k in L))}" for r in small), 'record/hearing_ties.tsv: the four smallest sums of the three lines, each senator alone')

TS = {r['term']: r for r in tsv('record/speakers/term_search.tsv')}
put('anthropic_hits', TS['Anthropic']['senate_hits'], 'record/speakers/term_search.tsv senate_hits')
put('nvidia_hits', TS['Nvidia']['senate_hits'], 'record/speakers/term_search.tsv senate_hits')

def hms(o):
    h, m, s = o.split(':'); t = round(int(h) * 3600 + int(m) * 60 + float(s)); return f'{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}'
tr = next(r for r in tsv('record/speakers/turns.tsv') if r['speaker'] == 'Lisa Blunt Rochester')
put('br_start', hms(tr['start_offset']), 'record/speakers/turns.tsv start_offset, to the nearest second')
put('br_end', hms(tr['end_offset']), 'record/speakers/turns.tsv end_offset, to the nearest second')
call = next(r for r in tsv('record/speakers/lines.tsv') if r['text'].strip() == 'CHAIR SCOTT: SENATOR ALSOBROOKS.')
put('alsobrooks_call', hms(call['start']), 'record/speakers/lines.tsv: the chair calls on Senator Alsobrooks, to the nearest second')
s23 = [r for r in SPK if r['member_key'] != 'bluntrochester']
put('n23_any', sum(any(F(r, k) > 0 for k in L) for r in s23), 'record/hearing_ties.tsv without bluntrochester')
for k, n in (('employees_usd', 'emp'), ('anthropac_usd', 'pac'), ('lobbyist_usd', 'lob')):
    put(f'n23_{n}_usd', usd(sum(F(r, k) for r in s23)), f'record/hearing_ties.tsv {k} without bluntrochester')
    put(f'n23_{n}_n', sum(F(r, k) > 0 for r in s23), f'record/hearing_ties.tsv {k} above zero without bluntrochester')
bt = sorted(SPK, key=lambda r: -F(r, 'senator_seconds'))
sp = F(bt[2], 'senator_seconds') - F(bt[5], 'senator_seconds')
put('spread_3_6', WORD.get(math.ceil(sp), str(math.ceil(sp))), f'record/hearing_ties.tsv senator_seconds: third longest minus sixth longest, {sp:.1f} s, rounded up')
put('longest2', ', '.join(r['member_key'] for r in bt[:2]), 'record/hearing_ties.tsv senator_seconds')

nb = tsv('record/db/member_named_bills.tsv')
put('s4281_backers', len({r['member_key'] for r in nb if r['bill'] == 'S. 4281' and r['member_key'] in keys}), 'record/db/member_named_bills.tsv, bill S. 4281, the 24')

mk = next(r for r in S if r['member_key'] == 'markey')
by = sorted(S, key=lambda r: -F(r, 'employees_usd'))
i = by.index(mk); v = F(mk, 'employees_usd'); after = v - 1500
up, dn = by[i - 1], by[i + 1]
moves = not (F(dn, 'employees_usd') < after)
put('markey_sentence', f"Edward J. Markey's employees' line is {usd(v)} (rank {mk['rank_of_100_by_employees']} of 100); with $1,500.00 off it is {usd(after)}, "
    + (f"still above {dn['senator']} at {usd(F(dn, 'employees_usd'))} (rank {dn['rank_of_100_by_employees']}) and below {up['senator']} at {usd(F(up, 'employees_usd'))} (rank {up['rank_of_100_by_employees']})."
       if not moves else f"not above {dn['senator']} at {usd(F(dn, 'employees_usd'))}: a rank moves."), 'record/senators_corrected.tsv employees_usd, rank_of_100_by_employees')
put('markey_rank_moves', 'yes' if moves else 'no', 'the sentence above')

with open(E / 'record/limits_figures.tsv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(('key', 'value', 'how')); w.writerows(OUT)
print('limits figures:', len(OUT))
