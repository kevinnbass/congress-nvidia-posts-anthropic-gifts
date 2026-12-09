"""Makes the two tables of record/ that the authors' figures are counted from, from the repository's own public tables:
- record/house_members_dec7.tsv: the House members on the lists of Dec. 7, 2026: the House rows of data/committees/MA1-all-committees/
  members.tsv less the members data/committees/MA1-all-committees/chamber_changes.tsv marks moved_to_senate or resigned_house; for each,
  from data/money/member_totals.tsv, the main count (anthropic_employee_all, every year the study holds), the gifts of Anthropic's PAC
  (anthropic_pac) and of lobbyists registered for Anthropic (anthropic_lobbyist), the study's any-channel flag, and the gifts from people
  who list Nvidia as employer (nvidia_employee_all);
- record/authors_lines_main_count.tsv: the lines of data/money/frozen_employee_gifts.tsv (the main count, one row per gift) of the
  draft's three authors, with the kind of committee each went to and the employer and occupation as filed.
The bioguide ids of the three authors: B001292 (Beyer), M001228 (Maloy), J000305 (Jacobs).
Usage: python3 -I -B build/make_record.py [--repo <the repository's root>] --out <new folder>
--repo defaults to the folder two levels above this entry (the repository's root, for an entry at figures/<name>/). With --compare
<folder> it also compares the two tables it made with those of <folder>, byte for byte. Refuses a file that exists; removes nothing.
Last line: 'make_record: PASS (...)' or 'make_record: FAIL (...)'."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTHORS = {'B001292': 'Don Beyer', 'M001228': 'Celeste Maloy', 'J000305': 'Sara Jacobs'}


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return h, [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=str(ROOT.parent.parent))
    ap.add_argument('--out', required=True)
    ap.add_argument('--compare', default='')
    a = ap.parse_args()
    repo = Path(a.repo)
    out = Path(a.out)
    for n in ('house_members_dec7.tsv', 'authors_lines_main_count.tsv'):
        if (out / n).exists():
            sys.exit(f'make_record: {out / n} exists')
    _, mem = tsv(repo / 'data' / 'committees' / 'MA1-all-committees' / 'members.tsv')
    _, chg = tsv(repo / 'data' / 'committees' / 'MA1-all-committees' / 'chamber_changes.tsv')
    _, tot = tsv(repo / 'data' / 'money' / 'member_totals.tsv')
    gh, gifts = tsv(repo / 'data' / 'money' / 'frozen_employee_gifts.tsv')
    gone = {r['study_bioguide'] for r in chg if r['change'] in ('moved_to_senate', 'resigned_house')}
    T = {r['bioguide']: r for r in tot}
    rows = ['bioguide\tname\tparty\tstate\tanthropic_employee_all\tanthropic_pac\tanthropic_lobbyist\tanthropic_any_channel\tnvidia_employee_all']
    n = 0
    for r in mem:
        if r['chamber'] != 'House' or r['bioguide'] in gone:
            continue
        t = T[r['bioguide']]
        if t['anthropic_employee_all'] != r['anthropic_employee_all']:
            sys.exit(f'make_record: FAIL (members.tsv and member_totals.tsv differ for {r["bioguide"]})')
        rows.append('\t'.join([r['bioguide'], r['name'], r['party'], r['state'], t['anthropic_employee_all'], t['anthropic_pac'],
                               t['anthropic_lobbyist'], t['anthropic_any_channel'], t['nvidia_employee_all']]))
        n += 1
    keep = ['member_key', 'bioguide', 'date', 'usd', 'kind', 'committee', 'filing_committee_id', 'filing_file', 'filing_line_no', 'employer_as_filed', 'occupation_as_filed']
    lines = ['\t'.join(keep)]
    for g in gifts:
        if g['bioguide'] in AUTHORS:
            lines.append('\t'.join(g[k] for k in keep))
    out.mkdir(parents=True, exist_ok=True)
    (out / 'house_members_dec7.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    (out / 'authors_lines_main_count.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    diff = []
    if a.compare:
        for name in ('house_members_dec7.tsv', 'authors_lines_main_count.tsv'):
            if (out / name).read_bytes() != (Path(a.compare) / name).read_bytes():
                diff.append(name)
        for d in diff:
            print(f'DIFFERS {d}')
    print(f'make_record: {"PASS" if not diff else "FAIL"} ({n} House members; {len(lines) - 1} lines of the three authors'
          f'{"; compared with " + str(len(diff)) + " of 2 tables differing" if a.compare else ""})')
    sys.exit(1 if diff else 0)


if __name__ == '__main__':
    main()
