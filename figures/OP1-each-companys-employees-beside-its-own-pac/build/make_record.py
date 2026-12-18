"""Makes the rows of the card and every text and mark of it from this folder's record: record/card_rows.tsv and elements.tsv.
Reads record/per_company_corrected.tsv (made by build/own_pac.py from the corrected employee lines) and record/pacs.tsv. The card draws measure M1 ($1,000 or more in all from people
who listed the company as employer), variant A (each PAC's payments Jan. 1, 2025 to Nov. 23, 2026), PAC recipients on all tied committees.
A company is ranked when its cell carries no "cannot move" mark of rule 8; ranked rows are sorted by the unrounded gap, largest first.
Shares and gaps are computed from the counts as exact fractions; a gap is printed rounded half up to whole points.
Usage: python3 -I -B build/make_record.py --out <new folder>   Refuses a folder that exists; removes nothing. Standard library only."""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

E = Path(__file__).resolve().parent.parent
TITLE = 'Anthropic had the largest gap among 16 companies at 55 percentage points.'  # the owner's ruling, word for word
NAMES = {'anthropic': 'Anthropic', 'microsoft': 'Microsoft', 'google': 'Google', 'comcast': 'Comcast', 'amazon': 'Amazon', 'goldman_sachs': 'Goldman Sachs',
         'meta': 'Meta', 'att': 'AT&T', 'qualcomm': 'Qualcomm', 'jpmorgan_chase': 'JPMorgan Chase', 'boeing': 'Boeing', 'pfizer': 'Pfizer',
         'lockheed_martin': 'Lockheed Martin', 'walmart': 'Walmart', 'nvidia': 'Nvidia', 'broadcom': 'Broadcom', 'micron': 'Micron', 'intel': 'Intel', 'amd': 'AMD'}
NOT_RANKED = ['amd', 'micron', 'nvidia']
MINUS = '\u2212'


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [ln.split('\t') for ln in lines[1:]], h


def half_up(q):
    """a Fraction rounded half up (away from zero at .5) to a whole number"""
    s = -1 if q < 0 else 1
    return s * int(abs(q) + Fraction(1, 2))


def signed(n):
    return f'+{n}' if n > 0 else (f'{MINUS}{-n}' if n < 0 else '0')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    rows, _ = tsv(E / 'record/per_company_corrected.tsv')
    cell = {r[0]: r for r in rows if r[1] == 'all tied committees' and r[2] == 'A' and r[3] == 'M1'}
    pacs, ph = tsv(E / 'record/pacs.tsv')
    pid = {}
    for p in pacs:
        pid.setdefault(p[0], []).append(p[1])
    R = []
    for co, r in cell.items():
        nR, wR, nO, wO = int(r[4]), int(r[5]), int(r[7]), int(r[8])
        own = Fraction(100 * wR, nR) if nR else None
        oth = Fraction(100 * wO, nO)
        gap = own - oth if own is not None else None
        R.append(dict(co=co, nR=nR, wR=wR, nO=nO, wO=wO, own=own, oth=oth, gap=gap, mark=r[11], table_gap=r[10]))
    ranked = sorted([x for x in R if x['mark'] == '-'], key=lambda x: (-x['gap'], x['co']))
    shown = [x for co in NOT_RANKED for x in R if x['co'] == co]
    if {x['co'] for x in R if x['mark'] != '-'} != set(NOT_RANKED):
        sys.exit('make_record: the companies marked "cannot move" are not ' + ', '.join(NOT_RANKED))
    n = len(ranked)
    out.mkdir(parents=True)
    (out / 'record').mkdir()
    cr = ['place\tcompany\tshown_as\tpac_ids\tpac_recipients\twith_1000_or_more\tshare_own_pac_recipients\tother_members\twith_1000_or_more_others\tshare_other_members'
          '\tgap_points\tgap_printed\tgap_in_per_company\tmark']
    for i, x in enumerate(ranked + shown, 1):
        f = lambda q: '' if q is None else f'{float(q):.4f}'  # noqa: E731
        cr.append(f'{i if i <= n else "-"}\t{x["co"]}\t{"ranked" if i <= n else "shown, not ranked"}\t{"+".join(pid[x["co"]])}\t{x["nR"]}\t{x["wR"]}\t{f(x["own"])}\t{x["nO"]}\t{x["wO"]}'
                  f'\t{f(x["oth"])}\t{f(x["gap"])}\t{signed(half_up(x["gap"])) if i <= n else "not ranked"}\t{x["table_gap"]}\t{x["mark"]}')
    (out / 'record/card_rows.tsv').write_text('\n'.join(cr) + '\n', encoding='utf-8')
    a1, a2, a3 = ranked[0], ranked[1], ranked[2]
    if a1['co'] != 'anthropic' or half_up(a1['gap']) != 55 or n != 16:
        sys.exit(f'make_record: the title no longer holds ({a1["co"]} {float(a1["gap"]):.2f}, {n} ranked)')
    CR = 'record/card_rows.tsv'
    el = ['element_id\tkind\ttext\tvalue\trests_on']
    T = lambda k, t, r: el.append(f'{k}\ttext\t{t}\t-\t{r}')  # noqa: E731
    D = lambda k, v, r: el.append(f'{k}\tdot\t-\t{v}\t{r}')  # noqa: E731
    T('kicker', "Each company's employees and its own PAC", CR + ' shown_as ranked')
    T('title', TITLE, CR + ' place 1, gap_printed; count of ranked rows')
    T('key.own', "members that company's own PAC gave to", CR + ' share_own_pac_recipients')
    T('key.other', 'other members', CR + ' share_other_members')
    T('key.gap', 'gap', CR + ' gap_printed')
    for i, x in enumerate(ranked, 1):
        r, src = f'r{i:02d}', f'{CR} place {i} {x["co"]}'
        first = i == 1
        T(f'{r}.name', NAMES[x['co']], src)
        T(f'{r}.gap', signed(half_up(x['gap'])) + (' points' if first else ''), src + ' gap_printed')
        D(f'{r}.mown', f'{"red" if first else "ink"} {float(x["own"]):.4f}', src + ' share_own_pac_recipients')
        D(f'{r}.moth', f'{"red" if first else "grey"} {float(x["oth"]):.4f}', src + ' share_other_members')
    for x in (0, 25, 50, 75, 100):
        T(f'axis.{x}', f'{x}%', 'axis')
    T('nr.label', 'Shown, not ranked: too few to compare', CR + ' shown_as, mark')
    for j, x in enumerate(shown, 1):
        u, src = f'u{j:02d}', f'{CR} {x["co"]}'
        T(f'{u}.name', NAMES[x['co']], src)
        if x['nR']:
            D(f'{u}.mown', f'muted {float(x["own"]):.4f}', src + ' share_own_pac_recipients')
            D(f'{u}.moth', f'grey {float(x["oth"]):.4f}', src + ' share_other_members')
            why = (f'PAC gave to {x["nR"]} members' if x['nR'] < 20 else f'employees gave $1,000 or more to {x["wR"] + x["wO"]} members')
        else:
            why = 'No PAC payment to a member in this period'
        T(f'{u}.note', why, src + ' mark')
    T('nopac', 'No company PAC found for Apple or OpenAI in the FEC file.', 'record/company_search.tsv (FEC committee master)')
    T('counted', "Share of members whose committees received at least $1,000 in total from that company's employees", 'record/per_company_corrected.tsv measure M1')
    T('foot', "533 members serving Nov. 26, 2026; committees tied to members (campaign committees, leadership PACs, joint fundraisers); each PAC's payments "
              "Jan. 1, 2025 to Nov. 23, 2026, net of voids and refunds (the study counts 87 recipients for AnthroPAC); matched filings since "
              'Jan. 1, 2025, archive through Dec. 3, 2026, coverage varies; source FEC.', 'record/pacs.tsv, record/pac_reports.tsv, rules.md')
    (out / 'elements.tsv').write_text('\n'.join(el) + '\n', encoding='utf-8')
    print(f'make_record: {n} ranked, {len(shown)} shown and not ranked; first {a1["co"]} {signed(half_up(a1["gap"]))}, '
          f'next {a2["co"]} {signed(half_up(a2["gap"]))}, {a3["co"]} {signed(half_up(a3["gap"]))}; {len(el) - 1} elements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
