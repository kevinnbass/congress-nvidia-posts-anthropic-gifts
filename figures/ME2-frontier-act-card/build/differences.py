"""Writes differences_from_the_study.tsv: one line for each of the study's columns of Anthropic's employees (data/money/member_totals.tsv,
row of member obernolte) whose amount differs from the amount the card takes (record.tsv row OB.all, the column anthropic_employee_all),
with the cause as record.tsv counts it from record/sponsor_lines_second_count.tsv (rows DIFF.twice_n, DIFF.twice and DIFF.lobby).
Run with the folder at figures/<entry>/ of the repository. Usage: python3 -I -B build/differences.py [--folder <this folder>]
Writes only differences_from_the_study.tsv; refuses it if it exists; removes nothing.
"""
import argparse
import sys
from pathlib import Path

COLS = ('anthropic_employee_all', 'anthropic_employee_since_2025', 'anthropic_employee_replay_all', 'anthropic_employee_replay_since_2025')


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    out = F / 'differences_from_the_study.tsv'
    if out.exists():
        sys.exit('refused: differences_from_the_study.tsv exists')
    rec = {r['id']: r for r in tsv(F / 'record.tsv')}
    card = float(rec['OB.all']['value'])
    row = [r for r in tsv(F.parent.parent / 'data/money/member_totals.tsv') if r['member_key'] == 'obernolte'][0]
    lines = [['member_key', 'channel', 'study_column', 'study_usd', 'card_usd', 'difference_usd', 'cause']]
    for c in COLS:
        d = float(row[c]) - card
        if abs(d) > 0.004:
            cause = (f"the second count, its matched filing replay, counts {rec['DIFF.twice_n']['printed']} lines that only the conduit itemises "
                     f"({rec['DIFF.twice']['printed']}), whose gifts the committee's own lines of that count also hold, and counts in this channel the gift of "
                     f"{rec['DIFF.lobby']['printed']} of the lobbyist registered by Anthropic itself, which the main count puts in the lobbyist channel "
                     "(counted from data/money/employee_lines.tsv: record/sponsor_lines_second_count.tsv)")
            lines.append(['obernolte', 'anthropic_employees', c, row[c], f'{card:.2f}', f'{d:.2f}', cause])
    out.write_text('\n'.join('\t'.join(x) for x in lines) + '\n')
    print(f'differences: {len(lines) - 1} lines of {len(COLS)} columns compared')


if __name__ == '__main__':
    main()
