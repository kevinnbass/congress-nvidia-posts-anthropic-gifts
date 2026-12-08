#!/usr/bin/env python3
"""Compares this figure's Anthropic amounts with the gifts study's own table in the same repository, member by member and
channel by channel, and writes one line per member and channel where the two differ.

This figure: record/fig_24_senators_anthropic_beside_owners.tsv, columns anthropic_employees_usd and anthropic_pac_usd (gifts
dated Jan. 1, 2025 or later). The study: ../../data/money/member_totals.tsv, columns anthropic_employee_since_2025 and
anthropic_pac_since_2025, matched to the member through ../../data/members/members.tsv (the member's name as this figure
prints it, chamber Senate). Both study files are in the repository tree two folders up; elsewhere the script stops and says so.

Usage: python3 -I -B build/differences.py --out FILE      (refuses an existing FILE)
Writes FILE (plain tab-separated text): senator, bioguide, channel, this_figure_usd, study_usd, difference_usd (this figure
minus the study). Prints one line: the lines written, by channel, and the largest difference."""
import argparse, sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / 'record' / 'fig_24_senators_anthropic_beside_owners.tsv'
STUDY = ROOT.parent.parent / 'data'
CH = (('employees', 'anthropic_employees_usd', 'anthropic_employee_since_2025'), ('PAC', 'anthropic_pac_usd', 'anthropic_pac_since_2025'))


def plain(p):
    lines = Path(p).read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    out = Path(ap.parse_args().out)
    mem_p, tot_p = STUDY / 'members' / 'members.tsv', STUDY / 'money' / 'member_totals.tsv'
    if not (mem_p.is_file() and tot_p.is_file()):
        print("differences: not run (the study's data/members/members.tsv and data/money/member_totals.tsv are not two folders up)")
        return 1
    members = plain(mem_p)
    study = {r['bioguide']: r for r in plain(tot_p)}
    lines = []
    for r in plain(FIG):
        m = [x for x in members if x['name'] == r['senator'] and x['chamber'] == 'Senate']
        if len(m) != 1:
            sys.exit(f"STOP: {r['senator']!r} matches {len(m)} Senate rows of members.tsv")
        b = m[0]['bioguide']
        for ch, mine, theirs in CH:
            a, s = Decimal(r[mine]), Decimal(study[b][theirs])
            if a != s:
                lines.append([r['senator'], b, ch, f'{a:.2f}', f'{s:.2f}', f'{a - s:.2f}'])
    with open(out, 'x', encoding='utf-8') as fh:
        fh.write('\t'.join(['senator', 'bioguide', 'channel', 'this_figure_usd', 'study_usd', 'difference_usd']) + '\n')
        fh.write(''.join('\t'.join(l) + '\n' for l in lines))
    big = max(lines, key=lambda l: abs(Decimal(l[5])))
    by = {ch: sum(1 for l in lines if l[2] == ch) for ch, _a, _b in CH}
    print(f"differences_from_the_study.tsv: {len(lines)} lines (employees {by['employees']}, PAC {by['PAC']}); "
          f"largest: {big[0]}, {big[2]}, this figure ${Decimal(big[3]):,.2f}, the study ${Decimal(big[4]):,.2f}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
