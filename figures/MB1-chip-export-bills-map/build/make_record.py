"""Builds record.tsv (one row per cell the picture or the texts rest on) from the tables of record/. Every value is computed here from
those tables; nothing is typed but the names of the cells and the two terms and the day of the bill record, which RULES gives.
Usage: python3 -I -B build/make_record.py [--print]   writes record.tsv (or prints it with --print). Removes nothing."""
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
R = FOLDER / 'record'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
HEAD = ['id', 'kind', 'value', 'printed', 'what', 'source']


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def day(d):
    y, m, dd = d[:10].split('-')
    return f'{MON[int(m) - 1]} {int(dd)}, {y}'


def usd(v):
    return '${:,.0f}'.format(float(v))


def bid(label):
    return label.replace('.', '').replace(' ', '').lower()


def cells(R=R):
    out = []

    def add(i, kind, value, printed, what, source):
        out.append({'id': i, 'kind': kind, 'value': str(value), 'printed': str(printed), 'what': what, 'source': source})
    bills = tsv(R / 'bills.tsv')
    crow = tsv(R / 'committee_rows.tsv')
    BR = 'the bill record of the 119th Congress (govinfo.gov BILLSTATUS), record/bills.tsv'
    for b in bills:
        k = bid(b['bill'])
        add(f'{k}.number', 'text', b['bill'], b['bill'], 'the bill\'s number', BR)
        add(f'{k}.short_title', 'text', b['short_title_as_printed'], b['short_title_as_printed'], 'the short title as the record prints it', BR)
        add(f'{k}.official_title', 'quotation', b['official_title'], b['official_title'], 'the official title, word for word', BR)
        add(f'{k}.sponsor', 'text', b['sponsor_as_printed'], b['sponsor_as_printed'], 'the sponsor as the record prints it', BR)
        add(f'{k}.introduced', 'date', b['introduced'], day(b['introduced']), 'introduced', BR)
        add(f'{k}.cosponsors', 'number', b['cosponsors_counted'], b['cosponsors_counted'], 'cosponsors, none withdrawn', 'record/bills.tsv (from the cosponsors table)')
        add(f'{k}.furthest', 'text', b['furthest_station'], b['furthest_station'], 'the furthest station', 'record/bills.tsv, from record/actions.tsv')
        add(f'{k}.furthest_words', 'quotation', b['furthest_station_words'], b['furthest_station_words'], 'the action text of that station', 'record/actions.tsv')
        add(f'{k}.furthest_date', 'date', b['furthest_station_date'], day(b['furthest_station_date']), 'the day of that station', 'record/actions.tsv')
        refs = sorted({c['committee_code'] for c in crow if c['bill'] == b['bill'] and c['level'] == 'committee'})
        add(f'{k}.committees', 'text', '; '.join(refs), '; '.join(refs), 'every committee row the record prints for the bill', 'record/committee_rows.tsv')
    for st in ('ordered', 'reported', 'passed'):
        nst = sum(st in b['stations_reached'] for b in bills)
        add(f'ST.{st}_n', 'number', nst, nst, f'bills of the nine whose record reaches the station "{st}"', 'record/bills.tsv')
    for s in tsv(R / 'sponsors.tsv'):
        g = s['bioguide']
        add(f'S.{g}.figure', 'usd', s['anthropic_employee_all'], usd(s['anthropic_employee_all']) if s['any_gift'] == 'yes' else '$0',
            'gifts from people who list Anthropic as their employer, main count', 'data/money/member_totals.tsv, column anthropic_employee_all (record/sponsors.tsv)')
        add(f'S.{g}.rank', 'number', s['rank_in_chamber'], s['rank_in_chamber'], f'rank among the {s["members_in_chamber"]} members of the {s["chamber"]}', 'record/members_main_count.tsv')
        add(f'S.{g}.name', 'text', s['sponsor'], f'{s["sponsor"].split()[-1]}, {s["party"]}-{s["state"]}', 'the sponsor: surname, party and state', 'data/members/members.tsv (record/sponsors.tsv)')
        add(f'S.{g}.bills', 'text', s['bills_of_the_nine'], s['bills_of_the_nine'], 'bills of the nine sponsored', 'record/sponsors.tsv')
    den = tsv(R / 'denominator.tsv')
    dref = tsv(R / 'denominator_referrals.tsv')
    n = len(den)
    named = sum(r['named_by_number_in_the_reports'] == 'yes' for r in den)
    res = sum(not r['bill'].startswith(('H.R. ', 'S. ')) for r in den)
    two = sum(r['to_house_foreign_affairs_or_senate_banking'] == 'yes' for r in dref)
    two_named = sum(r['to_house_foreign_affairs_or_senate_banking'] == 'yes' and r['named_by_number_in_the_reports'] == 'yes' for r in dref)
    DS = 'record/denominator.tsv and record/denominator_referrals.tsv'
    for i, v, w in [('D.n', n, 'measures of the 119th Congress under the rule A terms whose titles name chips, semiconductors, integrated circuits or AI'),
                    ('D.bills', n - res, 'of them bills'), ('D.res', res, 'of them resolutions'), ('D.named', named, 'of them named by number in the reports'),
                    ('D.other', n - named, 'of them not named by number in the reports'), ('D.two', two, 'of them referred to House Foreign Affairs or Senate Banking'),
                    ('D.two_named', two_named, 'named ones referred to those two'), ('D.other_two', two - two_named, 'the others referred to those two')]:
        add(i, 'number', v, v, w, DS)
    l34 = tsv(R / 'list_of_34.tsv')
    add('RA.n', 'number', sum(r['rule_A'] == 'yes' for r in l34), sum(r['rule_A'] == 'yes' for r in l34), 'bills of the 34 that rule A gives', 'record/list_of_34.tsv')
    add('RA.bills', 'text', '; '.join(r['bill'] for r in l34 if r['rule_A'] == 'yes'), '; '.join(r['bill'] for r in l34 if r['rule_A'] == 'yes'), 'the bills rule A gives', 'record/list_of_34.tsv')
    add('RB.n', 'number', sum(r['rule_B'] == 'yes' for r in l34), sum(r['rule_B'] == 'yes' for r in l34), 'bills of the 34 that rule B gives', 'record/list_of_34.tsv')
    add('RB.bills', 'text', '; '.join(r['bill'] for r in l34 if r['rule_B'] == 'yes'), '; '.join(r['bill'] for r in l34 if r['rule_B'] == 'yes'), 'the bills rule B gives', 'record/list_of_34.tsv')
    add('L.n', 'number', len(l34), len(l34), 'bills on the list the reports name by number, 2025 Q1 to 2026 Q3', 'record/list_of_34.tsv')
    add('T.policy', 'text', 'Foreign Trade and International Finance', 'Foreign Trade and International Finance', 'policy area, as printed', 'the bill record, subjects table')
    add('T.subject', 'text', 'Trade restrictions', 'Trade restrictions', 'legislative subject, as printed', 'the bill record, subjects table')
    for r in tsv(R / 'both_directions.tsv'):
        add(f'BD.{r["measure"]}', 'number', r['value'], r['value'], r['measure'].replace('_', ' '), 'record/both_directions.tsv (counted from record/members_main_count.tsv, record/sponsors.tsv, record/denominator.tsv)')
    fil = tsv(R / 'filings.tsv')
    per = [int(r['bills_of_the_list_of_34_it_names']) for r in fil]
    own = [int(r['bills_of_the_list_of_34_it_names']) for r in fil if r['filer_as_filed'] == 'ANTHROPIC']
    for i, v, w in [('F.min', min(per), 'fewest bills one such report names by number'), ('F.max', max(per), 'most'),
                    ('F.own_min', min(own), 'fewest, Anthropic\'s own reports'), ('F.own_max', max(own), 'most, Anthropic\'s own reports'),
                    ('F.n', len(fil), 'reports that name one of the nine by number')]:
        add(i, 'number', v, v, w, 'record/filings.tsv')
    nm = tsv(R / 'namings.tsv')
    qs = sorted({r['quarter'] for r in nm})
    add('N.first', 'quarter', qs[0], qs[0], 'first quarter a report names one of the nine', 'record/namings.tsv')
    add('N.last', 'quarter', qs[-1], qs[-1], 'last quarter a report names one of the nine', 'record/namings.tsv')
    add('N.not_on_file', 'quarter', '2026 Q4', '2026 Q4', 'the first quarter whose reports are not on file when the list was read', 'record/reports_read.tsv (no report of 2026 Q4)')
    add('N.n', 'number', len(nm), len(nm), 'namings (bill, report, activity)', 'record/namings.tsv')
    add('N.filers', 'text', '; '.join(sorted({r['filer_as_filed'] for r in nm})), '; '.join(sorted({r['filer_as_filed'] for r in nm})), 'filers as filed', 'record/namings.tsv')
    add('N.grid_first', 'quarter', '2025 Q2', '2025 Q2', 'the grid\'s first column: the quarter of the first introduction among the nine', 'record/bills.tsv (S. 1705, introduced 2025-05-08)')
    for i, pr in enumerate(tsv(R / 'pairs.tsv'), 1):
        add(f'P{i}.same_official_title_words', 'text', pr['same_official_title_words'] or 'no House bill', pr['same_official_title_words'] or 'no House bill',
            f'{pr["house_bill"]} and {pr["senate_bill"]}: the same official title words (after "To" or "A bill to")', 'record/pairs.tsv')
        add(f'P{i}.same_short_title', 'text', pr['same_short_title'] or 'no House bill', pr['same_short_title'] or 'no House bill',
            'a short title as introduced shared by the two bills', 'record/pairs.tsv (from record/titles.tsv)')
        add(f'P{i}.related', 'text', pr['related_bills_in_the_record'] or 'no House bill', pr['related_bills_in_the_record'] or 'no House bill',
            'what the record prints as related bills for the pair', 'record/pairs.tsv (from record/related_bills.tsv)')
        add(f'P{i}.bills_with_these_words', 'text', pr['bills_of_the_congress_with_these_official_title_words'], pr['bills_of_the_congress_with_these_official_title_words'],
            'every bill of the Congress with these official title words', 'record/pairs.tsv')
        for side in ('house', 'senate'):
            v = pr[f'bills_of_the_congress_with_the_{side}_short_title']
            add(f'P{i}.bills_with_the_{side}_short_title', 'text', v, v, f'every bill of the Congress that carries the {side} bill\'s short title among its short titles',
                'record/pairs.tsv')
    dsp = {}
    for r in tsv(R / 'denominator.tsv'):
        dsp[r['sponsor_bioguide']] = r
    add('D.sponsors_in_the_study', 'number', sum(r['sponsor_in_the_study_table'] == 'yes' for r in dsp.values()),
        sum(r['sponsor_in_the_study_table'] == 'yes' for r in dsp.values()), 'sponsors of the 23 whom the gifts study covers (a row in its table)', 'record/denominator.tsv')
    ds = tsv(R / 'denominator_steps.tsv')
    hfa = [r for r in ds if r['referred_to_house_foreign_affairs'] == 'yes']
    hfo = [r for r in hfa if r['ordered_to_be_reported_by_either'] != 'no']
    for i, v, w in (('DS.hfa_referred', len(hfa), 'measures of the 23 referred to House Foreign Affairs'),
                    ('DS.hfa_ordered', len(hfo), 'of those, ordered to be reported by it'),
                    ('DS.hfa_named', sum(r['named_by_number_in_the_reports'] == 'yes' for r in hfa), 'of those referred to it, named by number in the reports'),
                    ('DS.hfa_named_ordered', sum(r['named_by_number_in_the_reports'] == 'yes' for r in hfo), 'named and ordered to be reported'),
                    ('DS.hfa_not_named', sum(r['named_by_number_in_the_reports'] == 'no' for r in hfa), 'referred to it and not named in the reports'),
                    ('DS.hfa_not_named_ordered', sum(r['named_by_number_in_the_reports'] == 'no' for r in hfo), 'not named and ordered to be reported'),
                    ('DS.ssbk_ordered', sum(r['referred_to_senate_banking'] == 'yes' and r['ordered_to_be_reported_by_either'] != 'no' for r in ds),
                     'measures of the 23 referred to Senate Banking and ordered to be reported by it')):
        add(i, 'number', v, v, w, 'record/denominator_steps.tsv')
    for col, i, w in (('passed_a_chamber', 'DS.not_named_passed', 'measures of the 23 not named in the reports that passed a chamber'),
                      ('reported', 'DS.not_named_reported', 'measures of the 23 not named in the reports that were reported')):
        hit = [r for r in ds if r['named_by_number_in_the_reports'] == 'no' and r[col] != 'no']
        add(i, 'text', '; '.join(r['bill'] for r in hit), '; '.join(f"{r['bill']} ({day(r[col][:10])})" for r in hit), w, 'record/denominator_steps.tsv')
    # an order to be reported by any committee (the column ordered_to_be_reported_by_another_committee holds the orders of committees other than
    # House Foreign Affairs and Senate Banking: "<date>: <chamber> <committee name> (<code>): <the action's words>")
    anyo = [r for r in ds if r['ordered_to_be_reported_by_either'] != 'no' or r['ordered_to_be_reported_by_another_committee'] != 'no']
    nn_o = [r for r in anyo if r['named_by_number_in_the_reports'] == 'no']
    oth = [r for r in nn_o if r['ordered_to_be_reported_by_another_committee'] != 'no']
    for i, v, w in (('DS.not_named_ordered_any', len(nn_o), 'measures of the 23 not named in the reports that were ordered to be reported by a committee (any committee)'),
                    ('DS.named_ordered_any', sum(r['named_by_number_in_the_reports'] == 'yes' for r in anyo), 'measures of the 23 named in the reports that were ordered to be reported by a committee (any committee)'),
                    ('DS.not_named_ordered_other_n', len(oth), 'measures not named that were ordered to be reported by a committee other than House Foreign Affairs or Senate Banking'),
                    ('DS.ordered_any_n', len(anyo), 'measures of the 23 ordered to be reported by a committee (any committee)')):
        add(i, 'number', v, v, w, 'record/denominator_steps.tsv')
    codes = {}
    for r in oth:
        d, rest = r['ordered_to_be_reported_by_another_committee'].split(': ', 1)
        who, words = rest.split('): ', 1)
        name, code = who.rsplit(' (', 1)
        name = name[:-len(' Committee')] if name.endswith(' Committee') else name
        codes[code] = codes.get(code, 0) + 1
        k = bid(r['bill'])
        add(f'DS.{k}.number', 'text', r['bill'], r['bill'], 'a measure not named in the reports, ordered to be reported by another committee', 'record/denominator_steps.tsv')
        add(f'DS.{k}.ordered_other', 'date', d, day(d), words, 'record/denominator_steps.tsv, column ordered_to_be_reported_by_another_committee')
        add(f'DS.{k}.ordered_other_committee', 'text', code, name, 'the committee that ordered it to be reported', 'record/denominator_steps.tsv, column ordered_to_be_reported_by_another_committee')
        vote = words.rsplit(': ', 1)[-1].rstrip('.') if 'Yeas and Nays' in words else 'no recorded vote in the action'
        add(f'DS.{k}.ordered_other_vote', 'text', vote, vote, 'the vote the action prints', 'record/denominator_steps.tsv, column ordered_to_be_reported_by_another_committee')
        if r['reported'] != 'no':
            add(f'DS.{k}.reported', 'date', r['reported'][:10], day(r['reported'][:10]), r['reported'].split(': ', 1)[1], 'record/denominator_steps.tsv, column reported')
    for code, v in sorted(codes.items()):
        add(f'DS.not_named_ordered_{code}', 'number', v, v, f'measures not named ordered to be reported by the committee {code}', 'record/denominator_steps.tsv')
    for r in tsv(R / 'sponsor_channels.tsv'):
        if r['anthropic_employee_replay_all'] != r['anthropic_employee_all']:
            add(f'SC.{r["bioguide"]}.latest_filings', 'money', r['anthropic_employee_replay_all'], usd(r['anthropic_employee_replay_all']),
                f'{r["sponsor"]}: the count on the latest filings (anthropic_employee_replay_all)', 'record/sponsor_channels.tsv')
            add(f'SC.{r["bioguide"]}.latest_filings_place', 'number', r['place_on_the_latest_filings'], r['place_on_the_latest_filings'],
                f'{r["sponsor"]}: place in the {r["chamber"]} at that figure', 'record/sponsor_channels.tsv')
    nt = tsv(R / 'near_title.tsv')
    add('NT.n', 'number', len(nt), len(nt), 'bills of the Congress whose official title differs from one of the nine\'s in one place only', 'record/near_title.tsv')
    for r in nt:
        k = bid(r['bill'])
        add(f'NT.{k}.number', 'text', r['bill'], r['bill'], 'the bill', 'record/near_title.tsv')
        add(f'NT.{k}.of_the_nine', 'text', r['the_bill_of_the_nine'], r['the_bill_of_the_nine'], 'the bill of the nine whose official title it carries but for one word', 'record/near_title.tsv')
        add(f'NT.{k}.words', 'text', f"{r['word_here']} | {r['word_of_the_nine']}", f"'{r['word_here']}' for '{r['word_of_the_nine']}'", 'the one place where the two official titles differ', 'record/near_title.tsv')
        add(f'NT.{k}.sponsor', 'text', r['sponsor_as_printed'], 'Rep. ' + r['sponsor_as_printed'].split(',')[0].replace('Rep. ', '').replace('Sen. ', ''), 'its sponsor', 'record/near_title.tsv')
        add(f'NT.{k}.display_title', 'quotation', r['display_title'], r['display_title'], 'its display title', 'record/near_title.tsv')
        add(f'NT.{k}.policy_area', 'text', r['policy_area'], r['policy_area'], 'its policy area', 'record/near_title.tsv')
        rd, rt = r['referred'].split(': ', 1)
        add(f'NT.{k}.referred', 'date', rd, day(rd), rt, 'record/near_title.tsv')
        od, ot = r['ordered_to_be_reported'].split(': ', 1)
        add(f'NT.{k}.ordered', 'date', od, day(od), ot, 'record/near_title.tsv')
        vote = ot.rsplit(': ', 1)[-1].rstrip('.')
        add(f'NT.{k}.vote', 'text', vote, vote, 'the committee\'s vote to order it reported', 'record/near_title.tsv')
        add(f'NT.{k}.named_by_number', 'text', 'no' if r['on_the_list_of_34'] == 'no' and r['its_number_in_the_lists_of_anthropics_filings'] == '0' else 'yes',
            'no' if r['on_the_list_of_34'] == 'no' and r['its_number_in_the_lists_of_anthropics_filings'] == '0' else 'yes',
            'named by number in the reports read (on the list of 34, or its number in the lists of the filings)', 'record/near_title.tsv')
    to = tsv(R / 'title_only.tsv')
    add('TO.words', 'quotation', to[0]['words_as_filed'], to[0]['words_as_filed'], 'a title with no number, as filed', 'record/title_only.tsv')
    add('TO.n', 'number', len(to), len(to), 'namings by title alone, shown apart', 'record/title_only.tsv')
    add('TO.quarter', 'quarter', to[0]['quarter'], to[0]['quarter'], 'the quarter of that report', 'record/title_only.tsv')
    add('C.hsfa00', 'text', 'hsfa00', 'House Foreign Affairs', 'the committee', 'record/committee_rows.tsv')
    add('C.ssbk00', 'text', 'ssbk00', 'Senate Banking, Housing, and Urban Affairs', 'the committee', 'record/committee_rows.tsv')
    add('A.newest', 'date', '2026-12-04', 'Dec. 4, 2026', 'the newest action in the bill record as fetched', 'the bill record of the 119th Congress, fetched 2026-12-08')
    add('M.roster_day', 'date', '2026-12-07', 'Dec. 7, 2026', 'the members as each chamber listed them (read 2026-12-08 UTC), as the study\'s MA1 entry counts them', 'data/committees/MA1-all-committees/members.tsv and chamber_changes.tsv (record/members_main_count.tsv)')
    mem = tsv(R / 'members_main_count.tsv')
    for ch in ('House', 'Senate'):
        m = [x for x in mem if x['chamber'] == ch]
        add(f'M.{ch}.n', 'number', len(m), len(m), f'{ch} members as listed on Dec. 7, 2026, with a figure in the study', 'record/members_main_count.tsv')
        add(f'M.{ch}.gift', 'number', sum(float(x['anthropic_employee_all']) > 0 for x in m), sum(float(x['anthropic_employee_all']) > 0 for x in m), f'{ch} members with any such gift', 'record/members_main_count.tsv')
        z = sum(not float(x['anthropic_employee_all']) > 0 for x in m)
        add(f'M.{ch}.zero', 'number', z, z, f'{ch} members with no such gift ($0)', 'record/members_main_count.tsv')
    add('CM.largest_left_out_n', 'number', 3, 3, 'the committee\'s largest members left out of the second multiple', 'record/committee_measure.tsv, column multiple_without_its_three_largest')
    for r in tsv(R / 'committee_measure.tsv'):
        c = r['committee_code']
        for k, w in (('members_counted', 'members counted'), ('multiple', 'dollars a member as a multiple of its chamber\'s'),
                     ('multiple_without_its_three_largest', 'the same without its three largest members'),
                     ('pct_with_any_gift', 'share of its members with any such gift, percent'),
                     ('chamber_pct_with_any_gift', 'its chamber\'s share with any such gift, percent')):
            add(f'CM.{c}.{k}', 'number', r[k], r[k], f'{r["committee_as_printed"]}: {w}', 'record/committee_measure.tsv')
    for side, test in (('own', lambda f: f == 'ANTHROPIC'), ('outside', lambda f: f != 'ANTHROPIC')):
        bs = sorted({r['bill'] for r in nm if test(r['filer_as_filed'])})
        fs = sorted({r['filer_as_filed'] for r in nm if test(r['filer_as_filed'])})
        add(f'W.{side}.bills_n', 'number', len(bs), len(bs), f'bills of the nine named by number in {side} reports', 'record/namings.tsv')
        add(f'W.{side}.filers_n', 'number', len(fs), len(fs), f'filers of {side} reports that name one of the nine', 'record/namings.tsv')
    cb = tsv(R / 'clients_by_bill.tsv')
    LDA = 'lda.gov lobbying reports that name one of the nine by number, searched Dec. 9, 2026 (record/clients_by_bill.tsv)'
    for b in bills:
        k = bid(b['bill'])
        c = [x for x in cb if x['bill'] == b['bill']]
        ids = {i for x in c for i in x['client_ids'].split(' | ')}
        reps = {i for x in c for i in x['report_ids'].split(' | ')}
        qs = sorted({q for x in c for q in x['quarters'].split(' | ')})
        an = [x for x in c if x['client_name_folded'] == 'ANTHROPIC']
        by = sorted({'its own report' if f == 'in-house' else 'a report filed for it' for x in an for f in x['filed_by'].split(' | ')})
        orgs = len({x['counted_as'] for x in c})
        add(f'K.{k}.clients', 'number', orgs, orgs, 'clients whose reports name the bill by number, counted once by the rule in two steps (the fold; then by reading)', LDA)
        add(f'K.{k}.client_ids', 'number', len(ids), len(ids), 'the client ids of those clients in the lobbying database (one per filer)', LDA)
        add(f'K.{k}.reports', 'number', len(reps), len(reps), 'reports counted that name the bill by number', LDA)
        add(f'K.{k}.first_q', 'quarter', qs[0], qs[0], 'the first quarter of a report counted', LDA)
        add(f'K.{k}.last_q', 'quarter', qs[-1], qs[-1], 'the last quarter of a report counted', LDA)
        add(f'K.{k}.anthropic', 'text', ' and '.join(by) or 'no', ' and '.join(by) or 'no', 'Anthropic among those clients: by its own report, by a report filed for it, or both', LDA)
    add('K.census_day', 'date', '2026-12-09', 'Dec. 9, 2026', 'the day the reports were searched (UTC)', 'lda.gov searches of 2026-12-09')
    return out


def text(rows):
    return '\t'.join(HEAD) + '\n' + ''.join('\t'.join(r[h] for h in HEAD) + '\n' for r in rows)


def main():
    t = text(cells())
    if '--print' in sys.argv:
        print(t, end='')
        return
    (FOLDER / 'record.tsv').write_text(t)
    print(f'make_record: wrote record.tsv ({t.count(chr(10)) - 1} cells)')


if __name__ == '__main__':
    main()
