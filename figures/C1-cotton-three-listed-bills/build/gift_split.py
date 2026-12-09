"""His $106,000 by kind of committee, the shares his own committees report from the joint fundraising committee, the channels the tile
does not count, and his gift lines against the days drawn; each made from the tables of record/ and compared with record.tsv:
- record/cotton_gift_lines.tsv (his 18 lines of the study's data/money/frozen_employee_gifts.tsv): the lines and their sum, by kind and
  committee (the campaign committee, Cotton for Senate, Inc.; the joint fundraising committee, Cotton Majority Committee);
- record/cotton_jfc_shares.tsv (the study's published figures/MS6-cotton-card/record/jfc_shares/shares_cotton.tsv): the shares in memo
  receipts to Cotton for Senate and to his leadership PAC, Republican Majority Fund, and what of the joint committee's gifts no share
  shows;
- record/cotton_member_totals_row.tsv (his row of the study's data/money/member_totals.tsv): the figure, Anthropic's PAC and the
  lobbyists named on Anthropic's filings, which the tile does not count;
- the days of his lines against the five days the card draws (record.tsv r1 to r3 steps): how many lines fall on a drawn day and on
  which, and how many drawn days carry no line.
Planted faults, each of which must be refused. Usage: python3 -I -B build/gift_split.py   (reads only; prints a last line PASS or FAIL)"""
import sys
from decimal import Decimal
from pathlib import Path

F = Path(__file__).resolve().parent.parent
CC, JFC = ('campaign committee', 'COTTON FOR SENATE, INC.'), ('joint fundraising committee', 'COTTON MAJORITY COMMITTEE')


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load():
    return {n: (F / n).read_text() for n in ('record.tsv', 'record/cotton_gift_lines.tsv', 'record/cotton_jfc_shares.tsv', 'record/cotton_member_totals_row.tsv')}


def m(x):
    return f'{Decimal(x):.2f}'


def count(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    g = tsv(d['record/cotton_gift_lines.tsv'])
    s = tsv(d['record/cotton_jfc_shares.tsv'])
    t = tsv(d['record/cotton_member_totals_row.tsv'])[0]
    cc = [Decimal(r['usd']) for r in g if (r['kind'], r['committee']) == CC]
    jf = [Decimal(r['usd']) for r in g if (r['kind'], r['committee']) == JFC]
    cfs = sum(Decimal(r['share_usd']) for r in s if r['receiving_committee'] == 'COTTON FOR SENATE, INC.')
    rmf = sum(Decimal(r['share_usd']) for r in s if r['receiving_committee'] == 'REPUBLICAN MAJORITY FUND')
    drawn = sorted({v for k, v in R.items() if k.startswith('r') and '.st' in k and k.endswith('.date')})
    on = [r for r in g if r['date'] in drawn]
    got = {'COT.lines': len(g), 'COT.fig': m(sum(Decimal(r['usd']) for r in g)), 'COT.cc.n': len(cc), 'COT.cc.usd': m(sum(cc)),
           'COT.jfc.n': len(jf), 'COT.jfc.usd': m(sum(jf)), 'COT.other_kinds': len(g) - len(cc) - len(jf),
           'COT.share.cfs': m(cfs), 'COT.share.rmf': m(rmf), 'COT.share.total': m(cfs + rmf), 'COT.share.not_on_file': m(sum(jf) - cfs - rmf),
           'COT.pac': m(t['anthropic_pac']), 'COT.lobbyist': m(t['anthropic_lobbyist']), 'COT.fig.row': m(t['anthropic_employee_all']),
           'COT.lines.on_drawn_day': len(on), 'COT.lines.on_drawn_day.which': '; '.join(f"{r['date']} {m(r['usd'])} {r['kind']}" for r in on),
           'COT.drawn_days_without': sum(1 for x in drawn if x not in {r['date'] for r in g}), 'COT.drawn_days': len(drawn)}
    want = dict(R, **{'COT.fig.row': R.get('COT.fig')})
    faults = [f'{k}: counted {v}, record.tsv prints {want.get(k)}' for k, v in got.items() if str(v) != str(want.get(k))]
    return got, faults


def sub(d, key, a, b):
    if a not in d[key]:
        raise SystemExit(f'planted fault could not be placed: {a[:40]}')
    return dict(d, **{key: d[key].replace(a, b, 1)})


PLANTS = [('a line moved to the other committee', lambda d: sub(d, 'record/cotton_gift_lines.tsv', 'campaign committee\tCOTTON FOR SENATE, INC.', 'joint fundraising committee\tCOTTON MAJORITY COMMITTEE')),
          ('a share moved', lambda d: sub(d, 'record/cotton_jfc_shares.tsv', '\t2000.00\t', '\t2500.00\t')),
          ('the PAC moved', lambda d: sub(d, 'record.tsv', 'COT.pac\t2500.00', 'COT.pac\t2000.00')),
          ('a gift line moved to a drawn day', lambda d: sub(d, 'record/cotton_gift_lines.tsv', '\t2026-06-03\t', '\t2026-08-05\t'))]


def main():
    d = load()
    got, faults = count(d)
    print(f"split: {got['COT.lines']} lines, ${got['COT.fig']}: campaign committee {got['COT.cc.n']} lines ${got['COT.cc.usd']}; joint fundraising committee "
          f"{got['COT.jfc.n']} lines ${got['COT.jfc.usd']}; other kinds {got['COT.other_kinds']}")
    print(f"shares in memo receipts: Cotton for Senate ${got['COT.share.cfs']}, Republican Majority Fund ${got['COT.share.rmf']}, together ${got['COT.share.total']}; "
          f"not in their filings on file ${got['COT.share.not_on_file']}")
    print(f"not in the tile: Anthropic's PAC ${got['COT.pac']}; lobbyists named on Anthropic's filings ${got['COT.lobbyist']}")
    print(f"days: {got['COT.lines.on_drawn_day']} line on a drawn day ({got['COT.lines.on_drawn_day.which']}); {got['COT.drawn_days_without']} of the "
          f"{got['COT.drawn_days']} days drawn carry no line")
    print(f'record.tsv: {len(got)} items, {len(faults)} faults')
    for x in faults:
        print('  FAULT', x)
    refused = sum(1 for _, p in PLANTS if count(p(d))[1])
    for what, p in PLANTS:
        if not count(p(d))[1]:
            print('  PLANTED FAULT NOT REFUSED:', what)
    print(f'planted faults: {refused} of {len(PLANTS)} refused')
    ok = not faults and refused == len(PLANTS)
    print('gift_split:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
