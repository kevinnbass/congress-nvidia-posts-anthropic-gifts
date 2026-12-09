"""Makes record.tsv (every name, count, date and quoted text the card and its texts use, each with its source) and elements.tsv
(every text the card would draw, in reading order) from the tables of record/.

Usage: python3 -I -B build/make_record.py [--out <folder>]
Writes record.tsv and elements.tsv in this folder, or in --out; refuses a file that exists; removes nothing.
"""
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
REC = FOLDER / 'record'
KEY = {'Anthropic': 'ant', 'OpenAI': 'oai', 'Google (and Alphabet)': 'goo', 'Microsoft': 'msf', 'Meta': 'met', 'Amazon': 'amz',
       'Apple': 'apl', 'IBM': 'ibm', 'xAI': 'xai', 'X Corp.': 'xco'}
WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def day(d):
    return f'{MONTHS[d.month - 1]} {d.day}, {d.year}'


def washington_day(utc):
    """A UTC time of December (Eastern Standard Time, UTC-5) as the day in Washington."""
    t = datetime.strptime(utc, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) - timedelta(hours=5)
    return day(t)


def build():
    rows = []

    def add(i, kind, value, printed, what, source, words=''):
        rows.append({'id': i, 'kind': kind, 'value': str(value), 'printed': str(printed), 'what': what, 'source': source, 'source_words': words})

    for r in tsv(REC / 'fixed_rows.tsv'):
        rows.append(r)
    comps = tsv(REC / 'companies.tsv')
    filings = tsv(REC / 'company_filings.tsv')
    forms = tsv(REC / 'name_forms.tsv')
    passages = {r['company']: r for r in tsv(REC / 'ai_passages.tsv') if r['order'] == '1'}
    added = {r['company']: r for r in tsv(REC / 'ai_passages.tsv') if r['order'] == '2'}
    clients = tsv(REC / 'clients_naming.tsv')
    pos = tsv(REC / 'positions.tsv')
    assoc = tsv(REC / 'associations.tsv')
    # the rules
    a = [c for c in comps if c['rule_A_forum_member'] == 'yes']
    b = [c for c in comps if c['rule_B_fixed_list'] == 'yes']
    add('R.A_n', 'number', len(a), len(a), 'companies rule A gives (the Forum\'s members)', 'record/companies.tsv', 'rule_A_forum_member = yes')
    add('R.A_n_words', 'number', len(a), WORDS[len(a)], 'the same, in words', 'record/companies.tsv', 'rule_A_forum_member = yes')
    add('R.A_naming', 'number', sum(c['names_the_bill'] == 'yes' for c in a), sum(c['names_the_bill'] == 'yes' for c in a),
        'of them, companies whose third-quarter filings name the bill', 'record/companies.tsv', 'names_the_bill = yes')
    add('R.B_n', 'number', len(b), len(b), 'companies rule B gives (the ten named before the search)', 'record/companies.tsv', 'rule_B_fixed_list = yes')
    add('R.B_n_words', 'number', len(b), WORDS[len(b)], 'the same, in words', 'record/companies.tsv', 'rule_B_fixed_list = yes')
    add('R.B_naming', 'number', sum(c['names_the_bill'] == 'yes' for c in b), sum(c['names_the_bill'] == 'yes' for c in b),
        'of them, companies whose third-quarter filings name the bill', 'record/companies.tsv', 'names_the_bill = yes')
    add('R.B_nofiling', 'number', sum(c['names_the_bill'].startswith('no third') for c in b), sum(c['names_the_bill'].startswith('no third') for c in b),
        'of them, companies with no third-quarter filing found', 'record/companies.tsv', 'names_the_bill = no third-quarter filing found')
    taken = sorted(t for c in comps for t in c['filing_list_taken_utc'].split(' to '))
    add('L.taken', 'date', f'{taken[0]} to {taken[-1]}', washington_day(taken[0]), 'the times the lists of the companies\' filings were taken (UTC); the day in Washington',
        'record/companies.tsv', 'filing_list_taken_utc')
    add('L.taken_caps', 'date', f'{taken[0]} to {taken[-1]}', washington_day(taken[0]).upper(), 'the same day, in capitals for a column head', 'record/companies.tsv', 'filing_list_taken_utc')
    for c in comps:
        k = KEY[c['company']]
        own = [f for f in filings if f['company'] == c['company']]
        inhouse_reports = [f for f in own if f['in_house_or_outside'] == 'in-house' and f['filing_type'] != 'RR']
        add(f'{k}.short', 'name', c['short_name'], c['short_name'], 'the company, as the card names it', 'record/companies.tsv', c['company'])
        add(f'{k}.names', 'text', c['names_the_bill'], c['names_the_bill'], 'whether its third-quarter 2026 filings name the bill', 'record/companies.tsv', 'names_the_bill')
        add(f'{k}.filings', 'number', c['filings_read'], c['filings_read'], 'its third-quarter 2026 filings read', 'record/company_filings.tsv', 'rows of the company')
        add(f'{k}.inhouse', 'number', c['in_house_filings'], c['in_house_filings'], 'of them, filed by the company itself (in-house)', 'record/company_filings.tsv', 'in_house_or_outside = in-house')
        add(f'{k}.outside', 'number', c['outside_filings'], c['outside_filings'], 'of them, filed by outside firms registered for it', 'record/company_filings.tsv', 'in_house_or_outside = outside firm')
        no = int(c['outside_filings'])
        add(f'{k}.firms', 'number', c['outside_firms_n'], c['outside_firms_n'], 'the outside firms those filings come from (different registrants)', 'record/companies.tsv', 'outside_firms_n')
        if c['like_name_no_number']:
            add(f'{k}.like_name', 'quotation', c['like_name_no_number'], c['like_name_no_number'], f'a like name, with no number, in its own report ({c["like_name_filing"]})', 'record/like_names.tsv', c['like_name_no_number'])
        add(f'{k}.outside_naming', 'number', sum(int(f['acts_with 9925 (any form)']) + int(f['acts_with FRONTIER Act']) for f in own if f['in_house_or_outside'] == 'outside firm'),
            sum(int(f['acts_with 9925 (any form)']) + int(f['acts_with FRONTIER Act']) for f in own if f['in_house_or_outside'] == 'outside firm'),
            'issue areas of its outside firms\' filings that carry 9925 or "FRONTIER Act"', 'record/company_filings.tsv', 'acts_with, outside firm')
        add(f'{k}.outside_words', 'number', no, f'{no} outside firm' + ('' if no == 1 else 's'), 'the same, with its noun', 'record/company_filings.tsv', 'in_house_or_outside = outside firm')
        if inhouse_reports:
            add(f'{k}.filer', 'name', inhouse_reports[0]['client'], inhouse_reports[0]['client'], 'the client name its own report prints', 'record/company_filings.tsv', 'client, in-house')
        add(f'{k}.acts', 'number', c['activities_read'], c['activities_read'], 'issue areas (activities) read in those filings', 'record/company_filings.tsv', 'activities')
        add(f'{k}.acts_inhouse', 'number', sum(int(f['activities']) for f in inhouse_reports), sum(int(f['activities']) for f in inhouse_reports),
            'issue areas of its own (in-house) third-quarter report', 'record/company_filings.tsv', 'activities, in-house')
        n9925 = next(int(f['activities_with_the_form']) for f in forms if f['company'] == c['company'] and f['form'] == '9925 (any form)')
        add(f'{k}.acts_naming', 'number', n9925, n9925, 'issue areas of its filings whose text carries 9925 in any form', 'record/name_forms.tsv', 'form = 9925 (any form)')
        if c['words_as_filed']:
            add(f'{k}.words', 'quotation', c['words_as_filed'], c['words_as_filed'], 'the words as filed', 'record/companies.tsv', c['words_as_filed'])
        if c['company'] in passages:
            p = passages[c['company']]
            add(f'{k}.ai_passage', 'quotation', p['passage'], p['passage'], f'the passage the rule of record/ai_candidates.tsv gives, tier {p["tier"]} ({p["passage_is"]}; filing {p["filing_uuid"]}, issue area {p["activity"]})',
                'record/ai_passages.tsv', p['passage'])
            add(f'{k}.ai_whose', 'name', p['whose'], p['whose'], 'whose report the passage is in: its own, or the outside firm named as its filing prints it', 'record/ai_passages.tsv', p['registrant'])
        if c['company'] in added:
            p = added[c['company']]
            add(f'{k}.ai2_passage', 'quotation', p['passage'], p['passage'], f'the passage the added line of the rule gives (an outside firm\'s item on preemption, drawn after the first), tier {p["tier"]} ({p["passage_is"]}; filing {p["filing_uuid"]}, issue area {p["activity"]})',
                'record/ai_passages.tsv', p['passage'])
            add(f'{k}.ai2_whose', 'name', p['whose'], p['whose'], 'whose report the second passage is in: the outside firm named as its filing prints it', 'record/ai_passages.tsv', p['registrant'])

    aiw = tsv(REC / 'ai_words.tsv')
    for c in comps:
        if c['names_the_bill'] == 'no':
            nai = sum(1 for w in aiw if w['company'] == c['company'])
            add(f'{KEY[c["company"]]}.ai_n', 'number', nai, nai, 'issue areas of its filings that name artificial intelligence or AI', 'record/ai_words.tsv', 'rows of the company')
    # all clients
    add('N.clients', 'number', len(clients), len(clients), 'clients with a third-quarter 2026 report that names the bill', 'record/clients_naming.tsv', 'rows')
    add('N.acts', 'number', sum(int(c['activities_naming_the_bill']) for c in clients), sum(int(c['activities_naming_the_bill']) for c in clients),
        'issue areas of those reports that name the bill', 'record/clients_naming.tsv', 'activities_naming_the_bill')
    na = [c for c in clients if c['association'].startswith('yes')]
    add('N.assoc', 'number', len(na), len(na), 'of the clients, associations by the description or the name their filings print', 'record/clients_naming.tsv', 'association = yes')
    add('N.assoc_desc', 'number', sum(c['association'] == 'yes, by its description' for c in clients), sum(c['association'] == 'yes, by its description' for c in clients),
        'of them, by the description', 'record/clients_naming.tsv', 'association = yes, by its description')
    add('N.assoc_name', 'number', sum(c['association'] == 'yes, by its printed name' for c in clients), sum(c['association'] == 'yes, by its printed name' for c in clients),
        'of them, by the printed name (no description printed)', 'record/clients_naming.tsv', 'association = yes, by its printed name')
    add('N.unclear', 'number', sum(c['association'] == 'unclear' for c in clients), sum(c['association'] == 'unclear' for c in clients),
        'of the clients, those whose filings print no description and whose name holds none of the words', 'record/clients_naming.tsv', 'association = unclear')
    add('N.member_read', 'number', sum(r['result'] != 'membership not read' for r in assoc), sum(r['result'] != 'membership not read' for r in assoc),
        'associations whose membership was read', 'record/associations.tsv', 'result')
    ds_ = tsv(REC / 'descriptions.tsv')
    add('N.desc', 'number', len(ds_), len(ds_), 'of the clients, those whose filings print a description of the client', 'record/descriptions.tsv', 'rows')
    add('N.desc_reg', 'number', sum(d['printed_where'].startswith('its registration') for d in ds_), sum(d['printed_where'].startswith('its registration') for d in ds_),
        'of them, descriptions read in a registration', 'record/descriptions.tsv', 'printed_where')
    aiic = [a for a in assoc if a['client'] == 'AI INTEGRATORS COUNCIL']
    if aiic:
        n_ = len(aiic[0]['affiliated_organizations_listed'].split('; '))
        add('A.aiic_affiliated', 'number', n_, n_, 'organizations AI INTEGRATORS COUNCIL\'s registration lists as affiliated', 'record/associations.tsv', 'affiliated_organizations_listed')
    ff = tsv(REC / 'forum_filings.tsv')
    own = [r for r in ff if not r['search'].startswith('fmf_control')]
    add('FF.filings', 'number', sum(int(r['filings_of_the_forum']) for r in own), sum(int(r['filings_of_the_forum']) for r in own),
        'filings of the Frontier Model Forum, as client or registrant, in the searches of its own name', 'record/forum_filings.tsv', 'filings_of_the_forum')
    add('FF.searches', 'number', len(own), len(own), 'searches of its own name', 'record/forum_filings.tsv', 'rows but the control')
    ctl = [r for r in ff if r['search'].startswith('fmf_control')]
    add('FF.control', 'number', ctl[0]['records_held'], ctl[0]['records_held'], 'the control: filings a client-name search for "frontier" in 2026 returns', 'record/forum_filings.tsv', 'records_held')
    add('N.bill_searches', 'number', len(tsv(REC / 'bill_searches.tsv')), len(tsv(REC / 'bill_searches.tsv')), 'searches of the 2026 filings for the bill\'s own words', 'record/bill_searches.tsv', 'rows')
    bsa = [r for r in assoc if r['home_status'] not in ('', '200')]
    if bsa:
        add('A.bsa_status', 'number', bsa[0]['home_status'], bsa[0]['home_status'], f'the status {bsa[0]["client"]}\'s home page answered with', 'record/associations.tsv', 'home_status')
    ds = sorted(c['dt_posted'][:10] for c in clients)
    add('N.posted_first', 'date', ds[0], day(datetime.strptime(ds[0], '%Y-%m-%d')), 'the first day one of those reports was posted', 'record/clients_naming.tsv', 'dt_posted')
    add('N.posted_last', 'date', ds[-1], day(datetime.strptime(ds[-1], '%Y-%m-%d')), 'the last day one of those reports was posted', 'record/clients_naming.tsv', 'dt_posted')
    op = [p for p in pos if p['what_the_words_do'] == 'opposed']
    add('N.opposed', 'number', len(op), len(op), 'reports whose words as filed say opposed or in opposition', 'record/positions.tsv', 'what_the_words_do = opposed')
    add('N.opposed_words', 'number', len(op), WORDS[len(op)], 'the same, in words', 'record/positions.tsv', 'what_the_words_do = opposed')
    add('N.opposed_words_cap', 'number', len(op), WORDS[len(op)].capitalize(), 'the same, in words, at the start of a sentence', 'record/positions.tsv', 'what_the_words_do = opposed')
    add('N.changes', 'number', sum(p['what_the_words_do'] == 'sought changes or provisions' for p in pos), sum(p['what_the_words_do'] == 'sought changes or provisions' for p in pos),
        'reports whose words as filed say they sought changes or provisions in the bill', 'record/positions.tsv', 'what_the_words_do = sought changes or provisions')
    sup = sum(1 for c in clients if re.search(r'\bsupport', c['position_words'], re.I))
    add('N.support', 'number', sup, sup, 'reports whose words on the bill say support', 'record/clients_naming.tsv', 'position_words')
    add('N.support_words', 'number', sup, WORDS[sup], 'the same, in words', 'record/clients_naming.tsv', 'position_words')
    only = sum(1 for c in clients if c['position_words'] == 'names the bill only')
    add('N.only', 'number', only, only, 'reports that name the bill only, with no words on it', 'record/clients_naming.tsv', 'position_words = names the bill only')
    ab = tsv(REC / 'anthropic_bills.tsv')
    assert len({r['bills_by_number'] for r in ab}) == 1
    add('ant.bills_n', 'number', ab[0]['bills_by_number'], ab[0]['bills_by_number'], 'bills named by number (H.R. or S. and a number) under each issue area of its own report that names H.R. 9925',
        'record/anthropic_bills.tsv', 'bills_by_number')
    ls_ = tsv(REC / 'like_name_searches.tsv')
    add('LS.bills', 'number', ls_[0]['searched_n'], ls_[0]['searched_n'], 'bills whose title and official title were searched for the like name', 'record/like_name_searches.tsv', 'searched_n')
    add('LS.found', 'number', ls_[0]['found'], ls_[0]['found'], 'of them, bills whose titles hold "secure frontier"', 'record/like_name_searches.tsv', 'found')
    lb = tsv(REC / 'like_named_bill.tsv')[0]
    add('LNB.bill', 'text', lb['bill'], lb['bill'], 'a bill of a like name in the bill record', 'record/like_named_bill.tsv', 'bill')
    add('LNB.title', 'quotation', lb['title'], lb['title'], 'its title as the bill record prints it', 'record/like_named_bill.tsv', lb['title'])
    add('LNB.sponsor', 'name', lb['sponsor_as_printed'], lb['sponsor_as_printed'], 'its sponsor as the bill record prints the name', 'record/like_named_bill.tsv', 'sponsor_as_printed')
    add('LNB.introduced', 'date', lb['introduced'], day(datetime.strptime(lb['introduced'], '%Y-%m-%d')), 'the day it was introduced, as the bill record gives it', 'record/like_named_bill.tsv', 'introduced')
    add('LNB.ant_words', 'quotation', lb['anthropic_words_as_filed'], lb['anthropic_words_as_filed'], "Anthropic's own third-quarter report: its words on the bill, as filed", 'record/like_named_bill.tsv', lb['anthropic_words_as_filed'])
    add('LNB.ant_areas', 'number', lb['anthropic_issue_areas_naming_it'], lb['anthropic_issue_areas_naming_it'], "issue areas of Anthropic's own third-quarter report that name it", 'record/like_named_bill.tsv', 'anthropic_issue_areas_naming_it')
    add('LNB.ant_areas_of', 'number', lb['anthropic_issue_areas_of_the_report'], lb['anthropic_issue_areas_of_the_report'], "issue areas of that report", 'record/like_named_bill.tsv', 'anthropic_issue_areas_of_the_report')
    ln = tsv(REC / 'like_names.tsv')
    add('N.like', 'number', len(ln), len(ln), 'reports with a like name of the bill and no number, not counted', 'record/like_names.tsv', 'rows')
    return rows


def elements(rows):
    R = {r['id']: r['printed'] for r in rows}
    out = []
    for c in tsv(REC / 'card.tsv'):
        text = re.sub(r'\[\[([^\]]+)\]\]', lambda m: R[m.group(1)], c['frame'])
        out.append({'element_id': c['element_id'], 'block': c['block'], 'kind': c['kind'], 'size_px_on_1500': c['size_px_on_1500'],
                    'drawn': c['drawn'], 'rule_A': c['rule_A'], 'text': text, 'rests_on': c['rests_on'], 'length_chars': str(len(text))})
    return out


def write(p, rows):
    h = list(rows[0].keys())
    with open(p, 'x') as f:
        f.write('\t'.join(h) + '\n')
        for r in rows:
            vals = [str(r[k]) for k in h]
            assert all('\t' not in v and '\n' not in v for v in vals)
            f.write('\t'.join(vals) + '\n')


def main():
    out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else FOLDER
    rows = build()
    ids = [r['id'] for r in rows]
    assert len(ids) == len(set(ids)), 'an id twice'
    els = elements(rows)
    write(out / 'record.tsv', rows)
    write(out / 'elements.tsv', els)
    print(f'make_record: record.tsv {len(rows)} rows; elements.tsv {len(els)} texts')


if __name__ == '__main__':
    main()
