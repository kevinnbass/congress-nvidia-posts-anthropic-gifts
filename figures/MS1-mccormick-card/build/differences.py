"""Writes differences_from_the_study.tsv: for each member in the study whose money this card counts (record/members.tsv)
and each channel the card counts (Anthropic's employees; Nvidia's employees where the card draws them), one line for each
column of the gifts study's data/money/member_totals.tsv for that channel whose amount differs from the amount this card
takes for the member. The columns compared: anthropic_employee_all (the study's main count, every year it holds),
anthropic_employee_since_2025, anthropic_employee_replay_all and anthropic_employee_replay_since_2025 (its second count,
the matched filing replay); for Nvidia's employees, nvidia_employee_all and nvidia_employee_since_2025. The columns for
2026 alone (anthropic_employee_since_2026, anthropic_employee_replay_since_2026, nvidia_employee_since_2026) are not compared.

Reads the study's table two folders up, where this folder stands in the repository tree; elsewhere it says it was not run.
Usage: python3 -I -B build/differences.py --out <dir>/differences_from_the_study.tsv
Writes only the new file named by --out (it refuses a file that exists) and removes nothing.
"""
import argparse
import csv
import io
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
STUDY = FOLDER.parent.parent / 'data' / 'money' / 'member_totals.tsv'
CHANNELS = {'Anthropic employees': ['anthropic_employee_all', 'anthropic_employee_since_2025', 'anthropic_employee_replay_all',
                                    'anthropic_employee_replay_since_2025'],
            'Nvidia employees': ['nvidia_employee_all', 'nvidia_employee_since_2025']}


def plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def money(v):
    return f'${Decimal(v):,.2f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if not STUDY.exists():
        print("differences: not run: the study's data/money/member_totals.tsv is not two folders up (the folder is not in the repository tree)")
        return
    with open(STUDY, newline='', encoding='utf-8') as f:
        study = {r['bioguide']: r for r in csv.DictReader(f, delimiter='\t')}
    members = [m for m in plain(FOLDER / 'record' / 'members.tsv') if m['in_study'] == 'yes']
    named = plain(FOLDER / 'record' / 'named.tsv')
    used = {}
    for n in named:
        for ch, cols in CHANNELS.items():
            if n['column'] in cols:
                used[ch] = n['column']
    lines = []
    for m in members:
        for ch, mine in used.items():
            v = Decimal(m[mine])
            for col in CHANNELS[ch]:
                s = Decimal(study[m['bioguide']][col])
                if s != v:
                    lines.append([m['bioguide'], m['name'], ch, mine, f'{v:.2f}', col, f'{s:.2f}', f'{s - v:.2f}'])
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['bioguide', 'member', 'channel', 'this_figure_column', 'this_figure_usd', 'study_column', 'study_usd', 'study_minus_this_figure_usd'])
    w.writerows(lines)
    with open(a.out, 'x', encoding='utf-8', newline='') as f:
        f.write(buf.getvalue())
    if lines:
        big = max(lines, key=lambda r: abs(Decimal(r[7])))
        tail = f'; largest: {big[1]}, {big[2]}, this figure {money(big[4])} ({big[3]}), the study {money(big[6])} ({big[5]})'
    else:
        tail = '; the card\'s amounts equal every compared column of the study'
    print(f'differences_from_the_study.tsv: {len(lines)} lines (members compared {len(members)}; channels {", ".join(used)}){tail}')


if __name__ == '__main__':
    main()
