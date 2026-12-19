#!/usr/bin/env python3
"""Make the tables of this entry from its saved inputs alone (the bills' texts as introduced, read from govinfo.gov, in
govinfo_texts/; the bills' status files in govinfo/; the money tables in inputs/). Run from the entry's folder:
python3 -I build/make_tables.py
Writes tables/bills.tsv, tables/set_members.tsv, tables/apart_members.tsv, tables/money.tsv, tables/counts.json, tables/counts.tsv.
Stops when a quoted sentence is not found word for word in its bill's text.
Two sets: the MAIN set ("a government check"): members on a bill whose text has a government body take the model for
testing or evaluation (main=True below; which of them bar a release: BAR, ACCESS, NEITHER); the WIDER set adds the FRONTIER Act
(H.R. 9925), whose duty is an audit of a developer's compliance with its own framework and which would bar new State rules."""
import csv, json, os, re, sys
import xml.etree.ElementTree as ET
from decimal import Decimal as D

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
P = lambda *a: os.path.join(ROOT, *a)

CLASSES = {1: 'duty to test, evaluate or audit (in the set)', 2: 'registration only', 3: 'reporting only',
           4: 'the government evaluates; the developer need not submit', 5: 'other'}

# Each bill: its class by the reader's ruling (README, "The set"), the operative words quoted from its text (fragments
# joined by " ... " are each found word for word), the section, and whether it would also override State laws.
BILLS = [
 dict(bill='H.R. 9925', key='hr9925', main=False, cls=1, frontier=True,
      duty='a large developer must write and follow a safety framework that assesses each frontier model for catastrophic risk (sec. 4(a)) and have an independent third party audit its compliance with that framework every year; the largest must also retain a licensed verification organization for ongoing assessment; the Secretary of Commerce may suspend a model on an imminent catastrophic risk (sec. 8)',
      section='sec. 4(c); also sec. 4(a), 5(b)',
      quote='annually thereafter, a large frontier developer shall retain a third party to perform an independent audit of compliance with the frontier AI framework of such developer',
      preempt='yes, sec. 9(b)',
      preempt_quote='no State or political subdivision of a State may adopt or enforce any law, regulation, order, or other requirement that imposes new substantive obligations on artificial intelligence developers with respect to any Covered Subject Area'),
 dict(bill='S. 2938', key='s2938', main=True, cls=1, frontier=False,
      duty='developers of advanced AI systems must take part in an Energy Department testing and evaluation program and hand over code, data and weights on request; no deployment without compliance',
      section='sec. 4(a) and (b)',
      quote='No person may deploy an advanced artificial intelligence system for use in interstate or foreign commerce unless that person is in compliance with subsection (a)',
      preempt='no', preempt_quote=''),
 dict(bill='S. 5576', key='s5576', main=True, cls=1, frontier=False,
      duty='45 days before release, a developer of a frontier model must give a federal AI Safety Board access to the model, weights included; each developer must file and follow a safety plan with its own risk assessment',
      section='sec. 3(f); also sec. 4',
      quote='Not later than 45 calendar days before a developer introduces into interstate or foreign commerce a frontier artificial intelligence model, the developer shall make available to the Board access to the frontier artificial intelligence model',
      preempt='no', preempt_quote=''),
 dict(bill='S. 5856', key='s5856', main=True, cls=1, frontier=False,
      duty='no deployment of a frontier model until an independent evaluation is completed and the Director approves the deployment',
      section='sec. 9(a)',
      quote='a covered developer may not deploy an artificial intelligence model until an independent evaluation of the artificial intelligence model has been completed and the Director has approved the deployment',
      preempt='no (sec. 12: a federal floor)', preempt_quote=''),
 dict(bill='H.R. 9965', key='hr9965', main=True, cls=1, frontier=False,
      duty='the largest AI developers must take part in an Energy Department nuclear-risk testing program and give secure access to their models, weights included, for testing',
      section='sec. 2(b) and (c)(5)',
      quote='Large advanced artificial intelligence developers shall participate in the Program. ... fail to provide secure access to artificial intelligence, including model weights',
      preempt='no', preempt_quote=''),
 dict(bill='S. 5061', key='s5061', main=True, cls=1, frontier=False,
      duty='21 days before release, a provider of a frontier model must give the NSA’s AI Security Center access to the model, weights included, under the heading "Enabling testing of frontier artificial intelligence models prior to public release"; and register it',
      section='sec. 3(c); also sec. 3(d)(3)',
      quote='Not later than 21 calendar days before a provider introduces into interstate or foreign commerce a frontier artificial intelligence model, the provider shall make available to the Artificial Intelligence Security Center ... access to the frontier artificial intelligence model',
      preempt='no', preempt_quote=''),
 dict(bill='H.R. 10981', key='hr10981', main=True, cls=1, frontier=False,
      duty='rules must require a developer of a covered foundation model to give the NSA full access before deployment, and bar deployment until the NSA has evaluated it and the developer has carried out its recommendations (or the NSA misses its deadline)',
      section='sec. 2(a)(2) and (3)',
      quote='Require a developer of a covered foundation model to provide to the Director of the National Security Agency, prior to the initial deployment of a covered foundation model ... full access to the covered foundation model',
      preempt='yes, sec. 2(h) (State transparency and reporting rules on safety protocols and evaluations)',
      preempt_quote='No State or political subdivision thereof may establish, continue in effect, or enforce any law, regulation, or requirement that imposes a transparency, disclosure, or reporting obligation on a developer of a covered foundation model'),
 dict(bill='H.R. 11157', key='hr11157', main=False, cls=3, frontier=False,
      duty='developers must register and file quarterly reports on how far AI research is automated; the Secretary audits the records behind the reports, not the models',
      section='sec. 2(c)(1)',
      quote='A covered developer shall submit to the Secretary a disclosure report each calendar quarter',
      preempt='no', preempt_quote=''),
]
# What each main-set bill's text does about release (sentence and section in tables/bills.tsv, operative_words)
BAR = ['S. 2938', 'S. 5856', 'H.R. 10981']        # bars deployment
ACCESS = ['S. 5576', 'S. 5061']                    # access 45 and 21 days before release; bars nothing
NEITHER = ['H.R. 9965']                            # participation and access for testing; no release condition
EXTRA_HOW = {}
TEXTFILE = {'hr9925': 'BILLS-119hr9925ih', 's2938': 'BILLS-119s2938is', 's5576': 'BILLS-119s5576is',
            's5856': 'BILLS-119s5856is', 'hr9965': 'BILLS-119hr9965ih', 's5061': 'BILLS-119s5061is',
            'hr10981': 'BILLS-119hr10981ih', 'hr11157': 'BILLS-119hr11157ih'}


def bill_text(pkg):
    """The bill's words from govinfo's XML, every text node in order, spaces folded."""
    return norm(' '.join(ET.parse(P('govinfo_texts', pkg + '.xml')).getroot().itertext()))


def norm(t):
    return re.sub(r'\s+', ' ', t)


def rd(path):
    return list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))


def wr(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        for r in rows:
            w.writerow([r[h] for h in header])


def status(key):
    root = ET.parse(P('govinfo', f'BILLSTATUS-119{key}.xml')).getroot().find('bill')
    sp = [dict(bioguide=i.findtext('bioguideId'), full=i.findtext('fullName'), role='sponsor', date=root.findtext('introducedDate'),
               withdrawn='') for i in root.find('sponsors')]
    co = []
    if root.find('cosponsors') is not None:
        for i in root.find('cosponsors'):
            co.append(dict(bioguide=i.findtext('bioguideId'), full=i.findtext('fullName'),
                           role='original cosponsor' if i.findtext('isOriginalCosponsor') == 'True' else 'cosponsor',
                           date=i.findtext('sponsorshipDate'), withdrawn=i.findtext('sponsorshipWithdrawnDate') or ''))
    return dict(title=root.findtext('title'), introduced=root.findtext('introducedDate'), updated=root.findtext('updateDate'),
                url=root.findtext('legislationUrl'), people=sp + co)


SINCE = '2025-01-01'


def money_rows():
    """The three lines of Anthropic's side per member since Jan. 1, 2025, summed to the cent from the repository's own
    published tables (inputs/repo/, listed with path and sha256 in inputs/repo/SOURCES.tsv). Returns (members by
    bioguide, money by bioguide)."""
    mem = {r['bioguide']: r for r in rd(P('inputs', 'repo', 'members.tsv'))}
    z = lambda: dict(employees=D('0.00'), employees_gifts=0, pac=D('0.00'), pac_gifts=0, lobbyists=D('0.00'), lobbyists_gifts=0)
    out = {bg: z() for bg in mem}
    for r in rd(P('inputs', 'repo', 'employee_gifts.tsv')):
        if r['date'] >= SINCE:
            out[r['bioguide']]['employees'] += D(r['usd']); out[r['bioguide']]['employees_gifts'] += 1
    for r in rd(P('inputs', 'repo', 'anthropac_gifts.tsv')):
        if r['date'] >= SINCE and r['member_bioguide']:
            out[r['member_bioguide']]['pac'] += D(r['amount']); out[r['member_bioguide']]['pac_gifts'] += 1
    for r in rd(P('inputs', 'repo', 'anthropic_lobbyist_gifts.tsv')):
        if r['date'] >= SINCE:
            out[r['bioguide']]['lobbyists'] += D(r['amount_usd']); out[r['bioguide']]['lobbyists_gifts'] += 1
    for bg, o in out.items():
        o['total'] = o['employees'] + o['pac'] + o['lobbyists']
    return mem, out


def keeper_check(counts, MON):
    """The Congress repository keeper's recount (inputs/keeper/sg1_money_12.tsv) and mirror (sg1_mirror.tsv): every row and
    figure must equal this script's own, to the cent. Stops otherwise."""
    for k in rd(P('inputs', 'keeper', 'sg1_money_12.tsv')):
        o = MON[k['bioguide']]
        for mine, col in [(o['employees'], 'employees_since_2025_corrected'), (o['pac'], 'anthropac'), (o['lobbyists'], 'lobbyists_since_2025'),
                          (o['total'], 'three_lines_since_2025')]:
            if mine != D(k[col]):
                raise SystemExit(f"STOP: {k['name']} {col}: mine {mine}, the keeper's {k[col]}")
        if (o['employees_gifts'], o['pac_gifts'], o['lobbyists_gifts']) != (int(k['employees_gifts']), int(k['anthropac_gifts']), int(k['lobbyists_gifts'])):
            raise SystemExit(f"STOP: {k['name']}: gift counts differ from the keeper's")
    mir = {r['measure']: r['value'] for r in rd(P('inputs', 'keeper', 'sg1_mirror.tsv'))}
    for measure, key in [('members in the study table', 'all_members'), ('members with a gift on any of the three lines since 2025', 'all_members_with_gift'),
                         ('three lines since 2025, all members', 'all_total'), ('the 12 of the set', 'main_total'),
                         ('the 12 as a share of all, percent', 'main_share_of_all_percent'), ('members at 40000.00 or more', 'all_n_40000'),
                         ('of them in the set', 'all_n_40000_in_main'), ('of them not in the set', 'all_n_40000_not_in_main'),
                         ('sum of those at 40000.00 or more not in the set', 'all_total_40000_not_in_main')]:
        if str(counts[key]) != mir[measure]:
            raise SystemExit(f"STOP: {measure}: mine {counts[key]}, the keeper's {mir[measure]}")
    if not mir['the twelve largest of all members'].startswith(counts['largest_recipient'].split()[-1].lower() + ' ' + counts['largest_recipient_total']):
        raise SystemExit('STOP: the largest recipient differs from the keeper\'s')


def main():
    os.makedirs(P('tables'), exist_ok=True)
    mem, MON = money_rows()
    responses = {r['name']: r for r in rd(P('govinfo', 'responses.tsv')) if r['http_status'] == '200'}
    texts = {r['package']: r for r in rd(P('govinfo_texts', 'responses.tsv')) if r['http_status'] == '200'}
    bills_out, members = [], {}
    for b in BILLS:
        txt = bill_text(TEXTFILE[b['key']])
        tr = texts[TEXTFILE[b['key']]]
        for q in [b['quote'], b['preempt_quote']]:
            for frag in [x for x in q.split(' ... ') if x]:
                if frag not in txt:
                    raise SystemExit(f'STOP: quote not found in {b["bill"]}: {frag[:80]}')
        st = status(b['key'])
        rs = responses[b['key']]
        bills_out.append(dict(bill=b['bill'], short_title=st['title'], introduced=st['introduced'],
                              sponsor=next(x['full'] for x in st['people'] if x['role'] == 'sponsor'),
                              members_today=str(sum(1 for x in st['people'] if not x['withdrawn'])),
                              cls=str(b['cls']), class_name=CLASSES[b['cls']], main_set='yes' if b['main'] else 'no', what_it_requires=b['duty'], section=b['section'],
                              operative_words=b['quote'], overrides_state_laws=b['preempt'], override_words=b['preempt_quote'],
                              text_file='govinfo_texts/' + tr['file'], text_address=tr['address'], text_read_utc=tr['read_utc'], status_file='govinfo/' + rs['file'],
                              status_address=rs['address'], status_read_utc=rs['read_utc'], status_update=st['updated'],
                              congress_gov=st['url']))
        for x in st['people']:
            if x['withdrawn']:
                continue
            m = members.setdefault(x['bioguide'], dict(bioguide=x['bioguide'], full=x['full'], bills=[]))
            m['bills'].append(dict(bill=b['bill'], cls=b['cls'], role=x['role'], date=x['date'], frontier=b['frontier'], main=b['main'],
                                   status_file='govinfo/' + rs['file']))
    wr(P('tables', 'bills.tsv'), ['bill', 'short_title', 'introduced', 'sponsor', 'members_today', 'cls', 'class_name', 'main_set',
                                   'what_it_requires', 'section', 'operative_words', 'overrides_state_laws', 'override_words',
                                   'text_file', 'text_address', 'text_read_utc', 'status_file', 'status_address', 'status_read_utc', 'status_update', 'congress_gov'],
       bills_out)

    set_rows, apart = [], []
    for bg, m in members.items():
        t = mem[bg]
        in1 = [x for x in m['bills'] if x['cls'] == 1]
        row = dict(member=t['name'], bioguide=bg, party=t['party'], state=t['state'], chamber=t['chamber'],
                   bills='; '.join(f"{x['bill']} ({x['role']}, {x['date']})" for x in (in1 or m['bills'])),
                   bill_card=' + '.join(x['bill'] for x in in1),
                   bill_checks_models=' + '.join(x['bill'] for x in in1 if x['main']),
                   main_set='yes' if any(x['main'] for x in in1) else 'no',
                   only_frontier='yes' if in1 and all(x['frontier'] for x in in1) else 'no',
                   status_files='; '.join(sorted({x['status_file'] for x in (in1 or m['bills'])})))
        if in1:
            set_rows.append(row)
        else:
            row.update(ground='bill of class ' + ', '.join(str(x['cls']) for x in m['bills']), address='', words='')
            apart.append(row)
    # members whose only ground is a post of their own (a post is not a ground for this card)
    inset = {r['bioguide'] for r in set_rows} | {r['bioguide'] for r in apart}
    for c in rd(P('inputs', 'members_by_post.tsv')):
        if c['ground_kind'] == 'post' and c['bioguide'] not in inset:
            t = mem[c['bioguide']]
            apart.append(dict(member=t['name'], bioguide=c['bioguide'], party=t['party'], state=t['state'], chamber=t['chamber'],
                              bills='', bill_card='', only_frontier='no', status_files='', ground='own post only',
                              address=c['address'], words=c['ground']))
    # money: the repository's published tables, to the cent
    money = []
    for r in set_rows + apart:
        bg = r['bioguide']; o = MON[bg]
        money.append(dict(member=r['member'], bioguide=bg, in_set='yes' if r in set_rows else 'no',
                          employees=f"{o['employees']:.2f}", employees_gifts=str(o['employees_gifts']),
                          pac=f"{o['pac']:.2f}", pac_gifts=str(o['pac_gifts']),
                          lobbyists=f"{o['lobbyists']:.2f}", lobbyists_gifts=str(o['lobbyists_gifts']),
                          total=f"{o['total']:.2f}"))
    order = {m['bioguide']: (-D(m['total']), m['member']) for m in money}
    set_rows.sort(key=lambda r: order[r['bioguide']])
    apart.sort(key=lambda r: order[r['bioguide']])
    money.sort(key=lambda m: (m['in_set'] != 'yes',) + order[m['bioguide']])
    wr(P('tables', 'set_members.tsv'), ['member', 'bioguide', 'party', 'state', 'chamber', 'bill_card', 'bills', 'only_frontier',
                                         'main_set', 'bill_checks_models', 'status_files'], set_rows)
    wr(P('tables', 'apart_members.tsv'), ['member', 'bioguide', 'party', 'state', 'chamber', 'ground', 'bills', 'address', 'words'],
       apart)
    wr(P('tables', 'money.tsv'), list(money[0].keys()), money)

    M = {m['bioguide']: m for m in money}
    def tot(rows, col):
        return sum(D(M[r['bioguide']][col]) for r in rows)
    no_fr = [r for r in set_rows if r['only_frontier'] == 'no']
    no_fr_no_10981 = [r for r in no_fr if not all(x in ('H.R. 10981',) for x in r['bill_card'].split(' + '))]
    big = [r for r in set_rows if D(M[r['bioguide']]['total']) >= 40000]
    upd = {b['bill']: b['status_update'][:10] for b in bills_out}
    main = [r for r in set_rows if r['main_set'] == 'yes']
    main_big = [r for r in main if D(M[r['bioguide']]['total']) >= 40000]
    main_no9965 = [r for r in main if r['bill_checks_models'] != 'H.R. 9965']
    counts = dict(
        status_files_read_utc=max(b['status_read_utc'] for b in bills_out),
        as_of_main=max(upd[b['bill']] for b in BILLS if b['main']),
        as_of_wider=max(upd[b['bill']] for b in BILLS if b['cls'] == 1),
        main_count=len(main), main_d=sum(1 for r in main if r['party'] == 'D'), main_r=sum(1 for r in main if r['party'] == 'R'),
        main_senate=sum(1 for r in main if r['chamber'] == 'Senate'), main_house=sum(1 for r in main if r['chamber'] == 'House'),
        main_with_zero=sum(1 for r in main if D(M[r['bioguide']]['total']) == 0),
        main_total=f"{tot(main, 'total'):.2f}", main_employees=f"{tot(main, 'employees'):.2f}",
        main_pac=f"{tot(main, 'pac'):.2f}", main_lobbyists=f"{tot(main, 'lobbyists'):.2f}",
        main_n_40000=len(main_big), main_total_40000=f"{tot(main_big, 'total'):.2f}",
        main_employees_40000=f"{tot(main_big, 'employees'):.2f}", main_pac_40000=f"{tot(main_big, 'pac'):.2f}",
        main_lobbyists_40000=f"{tot(main_big, 'lobbyists'):.2f}",
        main_count_without_hr9965=len(main_no9965), main_total_without_hr9965=f"{tot(main_no9965, 'total'):.2f}",
        main_n_40000_without_hr9965=sum(1 for r in main_big if r['bill_checks_models'] != 'H.R. 9965'),
        main_total_40000_without_hr9965=f"{tot([r for r in main_big if r['bill_checks_models'] != 'H.R. 9965'], 'total'):.2f}",
        frontier_only_count=sum(1 for r in set_rows if r['only_frontier'] == 'yes'),
        main_bills=sum(1 for b in BILLS if b['main']),
        set_count=len(set_rows), set_count_without_frontier_act=len(no_fr),
        set_count_without_frontier_act_and_hr10981=len(no_fr_no_10981),
        set_d=sum(1 for r in set_rows if r['party'] == 'D'), set_r=sum(1 for r in set_rows if r['party'] == 'R'),
        set_senate=sum(1 for r in set_rows if r['chamber'] == 'Senate'), set_house=sum(1 for r in set_rows if r['chamber'] == 'House'),
        set_with_zero=sum(1 for r in set_rows if D(M[r['bioguide']]['total']) == 0),
        total_printed=f"{tot(set_rows, 'total'):.2f}", total_employees=f"{tot(set_rows, 'employees'):.2f}",
        total_pac=f"{tot(set_rows, 'pac'):.2f}", total_lobbyists=f"{tot(set_rows, 'lobbyists'):.2f}",
        total_without_frontier_act=f"{tot(no_fr, 'total'):.2f}",
        n_40000=len(big), total_40000=f"{tot(big, 'total'):.2f}",
        n_40000_without_frontier_act=sum(1 for r in big if r['only_frontier'] == 'no'),
        total_40000_without_frontier_act=f"{tot([r for r in big if r['only_frontier'] == 'no'], 'total'):.2f}",
        employees_40000=f"{tot(big, 'employees'):.2f}", pac_40000=f"{tot(big, 'pac'):.2f}",
        lobbyists_40000=f"{tot(big, 'lobbyists'):.2f}",
        apart_count=len(apart), class1_bills=sum(1 for b in BILLS if b['cls'] == 1))
    # the mirror over all 533 members (the repository's tables), the members on the FRONTIER Act alone, and bill by bill
    allm = list(MON.items())
    main_bg = {r['bioguide'] for r in main}
    big_all = [(bg, o) for bg, o in allm if o['total'] >= 40000]
    top_bg, top_o = max(allm, key=lambda x: x[1]['total'])
    fr = [r for r in set_rows if r['only_frontier'] == 'yes']
    all_total = sum(o['total'] for _, o in allm)
    extra = dict(
        all_members=len(allm), all_members_with_gift=sum(1 for _, o in allm if o['total'] != 0),
        all_total=f"{all_total:.2f}", main_share_of_all_percent=f"{(tot(main, 'total') * 100 / all_total).quantize(D('0.1'))}",
        all_n_40000=len(big_all), all_n_40000_in_main=sum(1 for bg, _ in big_all if bg in main_bg),
        all_n_40000_not_in_main=sum(1 for bg, _ in big_all if bg not in main_bg),
        all_total_40000_not_in_main=f"{sum(o['total'] for bg, o in big_all if bg not in main_bg):.2f}",
        all_members_not_in_main=len(allm) - len(main),
        largest_recipient=mem[top_bg]['name'], largest_recipient_total=f"{top_o['total']:.2f}",
        largest_recipient_backs_main_bill='yes' if top_bg in main_bg else 'no',
        frontier_only_members=[r['member'] for r in fr], frontier_only_total=f"{tot(fr, 'total'):.2f}",
        frontier_only_employees=f"{tot(fr, 'employees'):.2f}", frontier_only_pac=f"{tot(fr, 'pac'):.2f}",
        frontier_only_lobbyists=f"{tot(fr, 'lobbyists'):.2f}",
        main_bar_deployment_bills='; '.join(BAR), main_access_before_release_bills='; '.join(ACCESS), main_neither_bills='; '.join(NEITHER))
    for kind, bl in [('bar', BAR), ('access', ACCESS), ('neither', NEITHER)]:
        extra[f'main_members_{kind}'] = [r['member'] for r in main if any(b in r['bill_checks_models'].split(' + ') for b in bl)]
    extra['main_members_no_bar'] = [r['member'] for r in main if not any(b in r['bill_checks_models'].split(' + ') for b in BAR)]
    counts.update(extra)
    global EXTRA_HOW
    allh = 'over all members of inputs/repo/members.tsv, the three lines summed by build/make_tables.py from inputs/repo/'
    EXTRA_HOW = {k: ('count ' + allh if isinstance(v, int) else 'sum ' + allh if k.startswith('all_total') else allh, 'inputs/repo/SOURCES.tsv')
                 for k, v in extra.items() if k.startswith(('all_', 'largest', 'main_share'))}
    EXTRA_HOW['main_share_of_all_percent'] = ('main_total * 100 / all_total, to one place', 'tables/counts.tsv')
    EXTRA_HOW['largest_recipient_backs_main_bill'] = ('is the largest recipient of all members in the main set', 'tables/set_members.tsv')
    for k in extra:
        if k.startswith('frontier_only'):
            EXTRA_HOW[k] = ('members with only_frontier = yes (names, or sum of money.tsv ' + k.split('_')[-1] + ')', 'tables/money.tsv')
        if k.startswith('main_') and k.endswith('bills'):
            EXTRA_HOW[k] = ('bills of the main set by what the text does (BAR, ACCESS, NEITHER in build/make_tables.py; section and sentence in bills.tsv)', 'tables/bills.tsv')
        if k.startswith('main_members_'):
            EXTRA_HOW[k] = ('members of the main set whose bill_checks_models holds a bill of that kind', 'tables/set_members.tsv')
    keeper_check(counts, MON)
    json.dump(counts, open(P('tables', 'counts.json'), 'w', encoding='utf-8'), indent=1)
    # tables/counts.tsv: the same counts as rows (name, value, how it is computed, from which table)
    def how(k):
        sc = 'the main set (set_members.tsv main_set = yes)' if k.startswith('main') else 'the wider set (set_members.tsv in_set rows)'
        if k.startswith(('as_of', 'status_files')):
            return 'latest update date of the bill status files read', 'tables/bills.tsv'
        if k in ('main_bills', 'class1_bills'):
            return 'bills with main_set = yes' if k == 'main_bills' else 'bills of class 1', 'tables/bills.tsv'
        if k == 'apart_count':
            return 'rows', 'tables/apart_members.tsv'
        if isinstance(counts[k], int):
            return 'count of members of ' + sc + ' (key: ' + k + ')', 'tables/set_members.tsv'
        if k in EXTRA_HOW:
            return EXTRA_HOW[k]
        col = 'employees' if 'employees' in k else 'pac' if 'pac' in k else 'lobbyists' if 'lobbyists' in k else 'total'
        return 'sum of money.tsv ' + col + ' over ' + sc + ' (key: ' + k + ')', 'tables/money.tsv'
    with open(P('tables', 'counts.tsv'), 'w', encoding='utf-8') as f:
        f.write('name\tvalue\thow_computed\tfrom_table\n')
        for k, v in counts.items():
            h, t = how(k)
            f.write('\t'.join([k, '; '.join(v) if isinstance(v, list) else str(v), h, t]) + '\n')
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
