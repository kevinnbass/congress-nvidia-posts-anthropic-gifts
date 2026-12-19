#!/usr/bin/env python3
"""Write tables/card_numbers.tsv: every figure the four cards print, made again from the tables of this folder.
  python3 -I -B build/make_tables.py
Nothing is typed in but the keys' names. Dollars are summed as Decimal and written with two decimals."""
import collections
import csv
import os
import re
from decimal import Decimal as D

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
READ = 'words read from the sound'


def rows(name, root=ROOT):
    with open(os.path.join(root, 'tables', name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def f2(v):
    return f'{D(v):.2f}'


def one(rs, **kv):
    hit = [r for r in rs if all(r[k] == v for k, v in kv.items())]
    if len(hit) != 1:
        raise SystemExit(f'REFUSED: {len(hit)} rows match {kv}')
    return hit[0]


def numbers(root=ROOT, tables=None):
    """the list of (key, value, source); `tables` may hand in changed tables (the ladder's planted faults)"""
    T = (lambda n: tables[n]) if tables is not None else (lambda n: rows(n, root))
    ads, mem, subj, med, lab = T('ads.tsv'), T('members_named.tsv'), T('subjects.tsv'), T('dollars_by_medium.tsv'), T('tv_by_label.tsv')
    N = []
    add = lambda k, v, s: N.append((k, str(v), s))
    read = [a for a in ads if a['state_of_the_words'] == READ]
    add('ads_naming_a_member', len(ads), 'tables/ads.tsv, rows')
    add('ads_words_read', len(read), 'tables/ads.tsv, state_of_the_words')
    add('ads_read_praise_by_rule', sum(1 for a in read if a['class_by_the_rule_on_the_closing_words'] == 'praises the member'), 'tables/ads.tsv, class_by_the_rule_on_the_closing_words')
    add('ads_read_no_rule_matched', sum(1 for a in read if a['class_by_the_rule_on_the_closing_words'] != 'praises the member'), 'tables/ads.tsv')
    add('ads_read_praise_by_reader', sum(1 for a in read if a['class_by_a_reader_who_saw_only_the_words'] == 'praises the member'), 'tables/ads.tsv, class_by_a_reader_who_saw_only_the_words')
    add('ads_read_any_criticism_by_reader', sum(1 for a in read if a['that_reader_any_criticism_of_the_member'] != 'no'), 'tables/ads.tsv, that_reader_any_criticism_of_the_member')
    add('ads_not_read_video_page_only', sum(1 for a in ads if a['state_of_the_words'].startswith('a video whose page is saved')), 'tables/ads.tsv')
    add('ads_not_read_station_label_only', sum(1 for a in ads if a['state_of_the_words'].startswith("named on the stations' label only")), 'tables/ads.tsv')
    add('members_named', len(mem), 'tables/members_named.tsv, rows')
    for p in ('R', 'D'):
        add(f'members_named_party_{p}', sum(1 for r in mem if r['party'] == p), 'tables/members_named.tsv, party')
    G = 'gifts_from_people_who_name_anthropic_as_employer_usd'
    add('members_with_gifts', sum(1 for r in mem if D(r[G]) > 0), 'tables/members_named.tsv')
    add('gifts_sum_usd', f2(sum(D(r[G]) for r in mem)), 'tables/members_named.tsv')
    add('gift_lines', sum(int(r['gift_lines'] or 0) for r in mem), 'tables/members_named.tsv')
    for s in subj:
        add('subject_ads: ' + s['subject_by_keyword'], s['ads_read_that_hold_it'], 'tables/subjects.tsv')
        add('subject_tv_invoiced_usd: ' + s['subject_by_keyword'], f2(s['tv_invoiced_usd']), 'tables/subjects.tsv')
    for r in med:
        add('low_usd: ' + r['medium'], f2(r['low_usd']), 'tables/dollars_by_medium.tsv')
        add('high_usd: ' + r['medium'], f2(r['high_usd']), 'tables/dollars_by_medium.tsv')
    tot = one(lab, label='TOTAL with Missouri')
    add('tv_invoiced_usd', f2(tot['invoiced_gross']), 'tables/tv_by_label.tsv, row TOTAL with Missouri')
    add('tv_on_an_affidavit_usd', f2(tot['affidavit_of_performance_gross']), 'tables/tv_by_label.tsv')
    add('tv_ordered_no_invoice_usd', f2(tot['ordered_gross_of_buys_without_invoice']), 'tables/tv_by_label.tsv')
    add('stations_index_read_day', re.search(r'\d{4}-\d\d-\d\d', one(med, medium="TV, the stations' public files")['as_of']).group(0), 'tables/dollars_by_medium.tsv, as_of of the TV row')
    add('gifts_reports_on_file_by', re.search(r'\d{4}-\d\d-\d\d', one(med, medium='a TV ad reported to the FEC (one notice)')['as_of']).group(0),
        'the note PN3 of this repository (reports on file by this day); the same day in tables/dollars_by_medium.tsv, as_of of the FEC row')
    askc = collections.Counter(a['what_it_asks'] for a in read)
    for k in sorted(askc, key=lambda k: (askc[k], k)):
        add('ask_ads: ' + k, askc[k], 'tables/ads.tsv, what_it_asks')
    add('ask_ads: tell the member to keep going or to stand strong', askc['asks viewers to tell the member to keep going'] + askc['asks viewers to tell the member to stand strong'], 'tables/ads.tsv, what_it_asks')
    for who in ('Josh Hawley', 'Tom Cotton'):
        add('tv_invoiced_usd: ' + who, f2(one(mem, member=who)['tv_invoiced_usd']), 'tables/members_named.tsv')
    m20 = re.search(r'\$(\d+) million', one(T('quotes.tsv'), id='K08a')['the_words'])
    add('anthropic_page_feb12_2026_sum_usd', f2(int(m20.group(1)) * 1000000), 'tables/quotes.tsv id K08a, the_words')
    mo = [r for r in T('missouri_documents.tsv') if r['counted_as'] == 'invoice']
    add('missouri_station_invoices', len(mo), 'tables/missouri_documents.tsv, counted_as invoice')
    add('missouri_station_invoices_gross_usd', f2(sum(D(r['gross_usd']) for r in mo)), 'tables/missouri_documents.tsv, counted_as invoice, gross_usd')
    ar = [r for r in T('tv_buys.tsv') if r['group'] == 'AR-Cotton']
    add('arkansas_buys', len(ar), 'tables/tv_buys.tsv, group AR-Cotton')
    add('arkansas_buys_with_an_invoice', sum(1 for r in ar if int(r['invoices'] or 0) > 0), 'tables/tv_buys.tsv, group AR-Cotton, invoices')
    add('arkansas_station_invoices', sum(int(r['invoices'] or 0) for r in ar), 'tables/tv_buys.tsv, group AR-Cotton, invoices')
    add('arkansas_invoiced_usd', f2(sum(D(r['invoiced_gross']) for r in ar)), 'tables/tv_buys.tsv, group AR-Cotton, invoiced_gross')
    allm = T('all_members_and_the_same_gifts.tsv')
    has = lambda r: D(r['gifts_usd']) > 0
    add('all_members', len(allm), 'tables/all_members_and_the_same_gifts.tsv, rows')
    add('all_members_with_gifts', sum(1 for r in allm if has(r)), 'tables/all_members_and_the_same_gifts.tsv, gifts_usd above 0')
    for p in ('R', 'D'):
        add(f'all_members_party_{p}', sum(1 for r in allm if r['party'] == p), 'tables/all_members_and_the_same_gifts.tsv, party')
        add(f'all_members_party_{p}_with_gifts', sum(1 for r in allm if r['party'] == p and has(r)), 'tables/all_members_and_the_same_gifts.tsv, party, gifts_usd above 0')
        add(f'members_named_party_{p}_with_gifts', sum(1 for r in mem if r['party'] == p and D(r[G]) > 0), 'tables/members_named.tsv, party')
    for r in T('closing_frames.tsv'):
        add('ad_length_whole_seconds: ' + r['member'], r['length_whole_seconds'], 'tables/closing_frames.tsv')
        add('closing_frame_at_second: ' + r['member'], r['frame_at_second'], 'tables/closing_frames.tsv')
    return N


if __name__ == '__main__':
    N = numbers()
    with open(os.path.join(ROOT, 'tables', 'card_numbers.tsv'), 'w', encoding='utf-8', newline='') as f:
        f.write('key\tvalue\tsource\n')
        for k, v, s in N:
            f.write(f'{k}\t{v}\t{s}\n')
    print('card numbers', len(N))
