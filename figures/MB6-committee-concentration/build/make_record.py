"""Makes record.tsv from the tables in record/: every cell this figure draws, with its source table and row.
Usage: python3 -I -B build/make_record.py [--folder <this folder>] [--print]   Without --print it writes record.tsv; with --print it
writes nothing and prints the table (used to compare a rebuild with the file in the folder)."""
import argparse
import csv
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

COUNTED = ('primary referral', 'referred in addition', 'referred on arrival in the other chamber', 'original measure (the committee reported it)')


def tsv(p, quoted=False):
    """A table of record/: tab-separated, one header line. The seat table keeps the study's csv quoting (quoted=True); the others have none."""
    if quoted:
        with open(p, encoding='utf-8', newline='') as fh:
            return list(csv.DictReader(fh, delimiter='\t'))
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def q(x, places):
    return Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def dollars(x):
    return '${:,}'.format(int(q(x, 0)))


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def short_name(printed):
    """The row's name: the one rule of build/make_elements.py (row_label)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from make_elements import row_label
    return row_label(printed)


def build(F):
    R = F / 'record'
    out = []

    def add(i, kind, value, printed, what, source):
        out.append({'id': i, 'kind': kind, 'value': str(value), 'printed': str(printed), 'what': what, 'source': source})

    G = tsv(R / 'gifts_by_committee.tsv')
    CH = {r['chamber']: r for r in tsv(R / 'chambers.tsv')[:2]}
    seats = tsv(R / 'committee_seats_main_count.tsv', quoted=True)
    codes = {r['code']: r['bill_record_code'] for r in tsv(R / 'committee_codes.tsv')}
    refs = tsv(R / 'referrals.tsv')
    bills = tsv(R / 'bills_named.tsv')
    ai_all = tsv(R / 'ai_titled_bills.tsv')
    for b in ai_all:
        assert (b['class'] == 'in') == in_class(b), f"{b['bill_key']}: its column class does not follow the title rule"
    ai = [b for b in ai_all if in_class(b)]
    for ch, r in CH.items():
        k = ch[0]
        src = f"record/chambers.tsv, row {ch}"
        line = Decimal(r['dollars']) / Decimal(r['members'])
        add(f'CH.{k}.members', 'count', r['members'], r['members'], f'{ch} members counted on the lists of Dec. 7 and 8, 2026', src)
        add(f'CH.{k}.with', 'count', r['with_any_gift'], r['with_any_gift'], f'{ch} members with any gift', src)
        add(f'CH.{k}.pct', 'share', q(Decimal(r['with_any_gift']) / Decimal(r['members']) * 100, 1), f"{q(Decimal(r['with_any_gift']) / Decimal(r['members']) * 100, 1)}%", f'{ch} share of members with any gift', src)
        add(f'CH.{k}.dollars', 'amount', r['dollars'], dollars(r['dollars']), f'{ch} members\' dollars, all members', src)
        add(f'CH.{k}.line', 'amount', q(line, 2), dollars(line), f"{ch}'s dollars a member (its line, 1.0)", src + ': dollars over members')
        add(f'CH.{k}.line_cents', 'amount', q(line, 2), '${:,}'.format(q(line, 2)), f"{ch}'s dollars a member to the cent (the line is this, rounded to the dollar)", src + ': dollars over members')
    rows = []
    for n, g in enumerate(G, 1):
        c, ch = g['code'], g['chamber']
        k = ch[0]
        m, d = Decimal(g['members_counted']), Decimal(g['dollars'])
        line = Decimal(CH[ch]['dollars']) / Decimal(CH[ch]['members'])
        mult = (d / m) / line
        figs = sorted((Decimal(s['anthropic_employee_all']), s['bioguide'], s['study_name']) for s in seats if s['committee_code'] == c)
        figs.sort(key=lambda t: (-t[0], t[1]))
        assert len(figs) == int(m) and sum(f[0] for f in figs) == d, f'{c}: seats do not give the table\'s members and dollars'
        t3 = sum(f[0] for f in figs[:3])
        wo3 = ((d - t3) / (m - 3)) / line
        named = {}
        for x in refs:
            if x['code'] == codes[c] and not x['subcommittee'] and x['kind'] in COUNTED:
                named.setdefault(x['bill'], x['kind'])
        nai = sum(1 for b in ai if any(p.rsplit(': ', 1)[1] in COUNTED and p.rsplit(': ', 1)[0] == f"{ch} {ai_name(g['committee_as_printed'])}"
                                         for p in b['committees'].split('; ') if p))
        src = f'record/gifts_by_committee.tsv, line {n + 1}'
        add(f'{c}.name', 'text', short_name(g['committee_as_printed']), short_name(g['committee_as_printed']), f'{ch} committee: the name as the row prints it', src + ' (committee_as_printed, by the naming rule)')
        add(f'{c}.full', 'text', ' '.join(g['committee_as_printed'].split()), ' '.join(g['committee_as_printed'].split()), 'the name as its chamber\'s page prints it', src)
        add(f'{c}.members', 'count', g['members_counted'], g['members_counted'], 'members counted', src)
        add(f'{c}.with', 'count', g['with_any_gift'], g['with_any_gift'], 'members with any gift', src)
        add(f'{c}.pct', 'share', g['pct_with_any_gift'], g['pct_with_any_gift'] + '%', 'share of its members with any gift', src)
        add(f'{c}.dollars', 'amount', g['dollars'], dollars(g['dollars']), "its members' dollars", src)
        add(f'{c}.dpm', 'amount', q(d / m, 2), dollars(d / m), 'dollars a member', src + ': dollars over members_counted')
        add(f'{c}.mult', 'multiple', q(mult, 2), q(mult, 2), "dollars a member over its own chamber's dollars a member, rounded half up to two places",
            src + ' and record/chambers.tsv')
        add(f'{c}.wo3', 'multiple', q(wo3, 2), q(wo3, 2), "the same with its three largest members left out: dollars less their figures, over members less three, over the chamber's dollars a member",
            f'record/committee_seats_main_count.tsv, committee_code {c}')
        add(f'{c}.top3', 'text', '; '.join(f'{f[2]} {f[0]:.2f}' for f in figs[:3]), '(not drawn)', 'its three largest members and their figures (record only; no member is named on the picture)',
            f'record/committee_seats_main_count.tsv, committee_code {c}')
        add(f'{c}.top3share', 'share', q(t3 / d * 100, 1), f'{q(t3 / d * 100, 1)}%', 'the three largest members\' share of its dollars', f'record/committee_seats_main_count.tsv, committee_code {c}')
        add(f'{c}.named', 'count', len(named), len(named), 'bills of the list named by number that were referred to it', f'record/referrals.tsv, code {codes[c]}')
        add(f'{c}.named_list', 'text', '; '.join(f'{b} ({named[b]})' for b in sorted(named)), '(not drawn)', 'those bills and the kind of referral', f'record/referrals.tsv, code {codes[c]}')
        add(f'{c}.ai', 'count', nai, nai, 'AI-titled bills referred to it', f'record/ai_titled_bills.tsv, committees column, {ch} {ai_name(g["committee_as_printed"])}')
        rows.append({'c': c, 'ch': ch, 'k': k, 'mult': mult, 'wo3': wo3, 'named': len(named), 'm': int(m), 'ai': nai})
    for ch in ('House', 'Senate'):
        k = ch[0]
        sub = [r for r in rows if r['ch'] == ch]
        sub.sort(key=lambda r: -r['mult'])
        for i, r in enumerate(sub, 1):
            add(f"{r['c']}.rank", 'count', i, i, f'place among the {len(sub)} {ch} committees by the multiple', 'from the multiples above')
        w = [r for r in sub if r['named']]
        o = [r for r in sub if not r['named']]
        above = [r for r in sub if q(r['mult'], 2) > 1]
        add(f'BR.{k}.n', 'count', len(sub), len(sub), f'{ch} committees', 'record/gifts_by_committee.tsv')
        add(f'BR.{k}.n_with', 'count', len(w), len(w), f'{ch} committees referred a named bill', 'record/referrals.tsv')
        add(f'BR.{k}.n_without', 'count', len(o), len(o), f'{ch} committees referred none', 'record/referrals.tsv')
        add(f'BR.{k}.med_with', 'multiple', q(median([r['mult'] for r in w]), 2), q(median([r['mult'] for r in w]), 2), 'median multiple, committees referred a named bill (median of the exact multiples, then rounded)', 'from the multiples above')
        add(f'BR.{k}.med_without', 'multiple', q(median([r['mult'] for r in o]), 2), q(median([r['mult'] for r in o]), 2), 'median multiple, the others', 'from the multiples above')
        mw, mo = sum(r['mult'] for r in w) / len(w), sum(r['mult'] for r in o) / len(o)
        add(f'BR.{k}.mean_with', 'multiple', q(mw, 2), q(mw, 2), 'mean multiple, committees referred a named bill (mean of the exact multiples, then rounded)', 'from the multiples above')
        add(f'BR.{k}.mean_without', 'multiple', q(mo, 2), q(mo, 2), 'mean multiple, the others', 'from the multiples above')
        add(f'BR.{k}.above', 'count', len(above), len(above), f'{ch} committees above 1.0', 'from the multiples above')
        add(f'BR.{k}.above_with', 'count', sum(1 for r in above if r['named']), sum(1 for r in above if r['named']), 'of those, referred a named bill', 'from the multiples above')
        st = [r for r in above if q(r['wo3'], 2) > 1]
        add(f'BR.{k}.above_wo3', 'count', len(st), len(st), 'of those above 1.0, how many stay above it with their three largest members left out', 'from the multiples above')
        seats = sum(r['m'] for r in sub)
        chm = Decimal(CH[ch]['members'])
        add(f'BR.{k}.seats', 'count', seats, seats, f'{ch} committee seats counted (a member on several committees counts in each)', 'record/gifts_by_committee.tsv, members_counted summed')
        add(f'BR.{k}.seats_per_member', 'ratio', q(seats / chm, 2), q(seats / chm, 2), f'{ch} committee seats a member', 'the seats over the chamber\'s members (record/chambers.tsv)')
        add(f'BR.{k}.sum_member_shares', 'share', q(seats / chm * 100, 1), f'{q(seats / chm * 100, 1)}%', f'{ch} committees\' shares of the chamber\'s members, added', 'the same')
        dsum = sum(Decimal(g['dollars']) for g in G if g['chamber'] == ch)
        ds = q(dsum / Decimal(CH[ch]['dollars']) * 100, 1)
        add(f'BR.{k}.sum_dollar_shares', 'share', ds, f'{ds}%', f'{ch} committees\' shares of the chamber\'s dollars, added', 'record/gifts_by_committee.tsv and record/chambers.tsv')
        for what, key in (('ai', 'bills with AI in the title referred'), ('named', 'named bills referred')):
            rho = spearman([float(r['mult']) for r in sub], [float(r[what]) for r in sub])
            add(f'BR.{k}.rho_{what}', 'correlation', f'{rho:.2f}', f'{rho:.2f}', f'{ch}: rank correlation (Spearman) of the multiple against the number of {key}', 'from the rows above')
        add(f'BR.{k}.small', 'count', sum(1 for r in sub if r['m'] < 15), sum(1 for r in sub if r['m'] < 15), 'committees with fewer than 15 members counted', 'record/gifts_by_committee.tsv')
    slin = next(g for g in G if g['code'] == 'SLIN')
    add('SLIN.ex_officio', 'count', slin['note'].split(' ex officio')[0], slin['note'].split(' ex officio')[0],
        'Senate Intelligence: ex officio members counted apart (the table\'s note)', 'record/gifts_by_committee.tsv, row SLIN, note')
    add('BL.n', 'count', len(bills), len(bills), 'bills that reports filed for Anthropic name by number', 'record/bills_named.tsv')
    add('BL.house', 'count', sum(1 for b in bills if b['bill'].startswith('H.')), sum(1 for b in bills if b['bill'].startswith('H.')), 'of them House bills', 'record/bills_named.tsv')
    add('BL.senate', 'count', sum(1 for b in bills if b['bill'].startswith('S.')), sum(1 for b in bills if b['bill'].startswith('S.')), 'of them Senate bills', 'record/bills_named.tsv')
    qs = sorted({x.strip() for b in bills for x in b['quarters_named'].split(',')})
    word = {'Q1': 'first', 'Q2': 'second', 'Q3': 'third', 'Q4': 'fourth'}
    add('BL.first_q', 'text', qs[0], f"{word[qs[0][-2:]]} quarter of {qs[0][:4]}", 'the first quarter whose reports name one', 'record/bills_named.tsv, quarters_named')
    add('BL.last_q', 'text', qs[-1], f"{word[qs[-1][-2:]]} quarter of {qs[-1][:4]}", 'the last quarter whose reports name one', 'record/bills_named.tsv, quarters_named')
    add('BL.period', 'text', '2025 Q1 to 2026 Q3', 'first quarter of 2025 to third quarter of 2026', 'the quarters of the reports read for the list',
        'the list\'s rule: every report filed for Anthropic for these quarters, in-house and outside firms; record/bills_named.tsv')
    add('RO.lists', 'text', '2026-12-07 and 2026-12-08', 'Dec. 7 and 8, 2026', "the committee lists counted: the House's and the Senate's of Dec. 7 and 8, 2026",
        'record/chambers.tsv, basis (the pages as read on 2026-12-08 UTC)')
    left = [b['bill_key'] for b in ai_all if not in_class(b)]
    add('AI.rows', 'count', len(ai_all), len(ai_all), 'rows of record/ai_titled_bills.tsv, those the title rule leaves out among them', 'record/ai_titled_bills.tsv')
    add('AI.left_out', 'text', '; '.join(left), '(not drawn)', 'rows the title rule leaves out: the letters AI there are the token AI/AN (American Indian and Alaska Native)', 'record/ai_titled_bills.tsv, column class')
    add('AI.n', 'count', len(ai), len(ai), 'bills of this Congress with AI in the title', 'record/ai_titled_bills.tsv, rows of class in')
    hai = [b for b in ai if b['bill_key'].startswith('h')]
    add('AI.house', 'count', len(hai), len(hai), 'of them House bills and resolutions', 'record/ai_titled_bills.tsv')
    hif = [b for b in hai if any(p.rsplit(': ', 1)[0] == 'House Energy and Commerce' and p.rsplit(': ', 1)[1] in COUNTED for p in b['committees'].split('; ') if p)]
    add('AI.house_IF00', 'count', len(hif), len(hif), 'House AI-titled bills and resolutions referred to House Energy and Commerce (the four kinds)', 'record/ai_titled_bills.tsv')
    bill = lambda b: b['bill_key'].rstrip('0123456789') in ('hr', 's')
    for i, rows_, what in (('AI.', ai, 'of this Congress'), ('AI.house_', hai, 'of the House'), ('AI.house_IF00_', hif, 'of the House referred to House Energy and Commerce')):
        add(f'{i}bills', 'count', sum(1 for b in rows_ if bill(b)), sum(1 for b in rows_ if bill(b)), f'AI-titled bills {what} (H.R. or S.)', 'record/ai_titled_bills.tsv, bill_key')
        add(f'{i}resolutions', 'count', sum(1 for b in rows_ if not bill(b)), sum(1 for b in rows_ if not bill(b)), f'AI-titled resolutions {what} (H.Res., S.Res. or S.Con.Res.)', 'record/ai_titled_bills.tsv, bill_key')
    sh = q(Decimal(len(hif)) / Decimal(len(hai)) * 100, 1)
    add('AI.house_IF00_pct', 'share', sh, f'{sh}%', 'share of the House AI-titled bills and resolutions referred to House Energy and Commerce', 'the two counts above')
    nb = sum(1 for b in bills if b['bill'].startswith('H.'))
    nif = len({x['bill'] for x in refs if x['code'] == codes['IF00'] and not x['subcommittee'] and x['kind'] in COUNTED})
    sh = q(Decimal(nif) / Decimal(nb) * 100, 1)
    add('BL.house_IF00_pct', 'share', sh, f'{sh}%', 'share of the named House bills referred to House Energy and Commerce', 'record/bills_named.tsv and record/referrals.tsv')
    return out


TITLE_RULE = re.compile(r"(?i)artificial intelligence|\bA\.I\.(?=\s|$|,)|\bAI\b(?!/AN\b)")


def in_class(b):
    """The title rule: the short or the official title holds "artificial intelligence", "A.I." or "AI" (any letter case), the letters AI
    standing for artificial intelligence; the token AI/AN (American Indian and Alaska Native) is not."""
    return bool(TITLE_RULE.search(b['title']) or TITLE_RULE.search(b['official_title']))


def ai_name(printed):
    n = ' '.join(printed.split())
    for p in ('Committee on the ', 'Committee on ', 'Permanent Select Committee on ', 'Select Committee on ', 'Special Committee on '):
        if n.startswith(p):
            n = n[len(p):]
            break
    return 'Committee on House Administration' if n == 'House Administration' else n


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk


def spearman(a, b):
    """Pearson's correlation of the ranks (ties take their mean rank)."""
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5


def text(rows):
    cols = ['id', 'kind', 'value', 'printed', 'what', 'source']
    return '\t'.join(cols) + '\n' + ''.join('\t'.join(r[c] for c in cols) + '\n' for r in rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--print', action='store_true')
    a = ap.parse_args()
    F = Path(a.folder)
    t = text(build(F))
    if a.print:
        print(t, end='')
    else:
        (F / 'record.tsv').write_text(t)
        print(f'record.tsv: {t.count(chr(10)) - 1} rows')


if __name__ == '__main__':
    main()
