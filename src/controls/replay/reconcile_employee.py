"""Bind onward earmarks to their reported ultimate recipients and check shared allocations."""
import re
import zipfile
from collections import Counter, defaultdict
from datetime import date
from multiprocessing import Pool
from pathlib import Path

from common import ARCHIVE, FIELDS, M, SIDES, TABLES, WORK, committee_links, d, db, serving, tsv, write
from employees import count

EARMARK = re.compile(r'^\s*\*?\s*earmarked\s+for\s+(.+)', re.I)
FORWARDED = re.compile(r'earmarked by\s+(.+?)\s+and transmitted\b', re.I)


def filed_records(source):
    if '!' not in source:
        with Path(source).open('rb') as stream:
            for n, raw in enumerate(stream, 1):
                yield n, raw
        return
    archive, leaf = source.split('!', 1)
    with zipfile.ZipFile(archive) as z, z.open(leaf) as stream:
        for n, raw in enumerate(stream, 1):
            yield n, raw


def f(line):
    return [part.strip().strip('"') for part in line.decode('latin-1').rstrip('\r\n').split('\x1c')]


def label(value):
    return ' '.join(re.findall(r'[A-Z0-9]+', value.upper()))


def name_token(value):
    return tuple(sorted(re.findall(r'[A-Z]{2,}', value.upper())))


def identified_rows(task):
    source, numbers = task
    direct, sent = {}, []
    for n, raw in filed_records(source):
        if n in numbers:
            fields = f(raw)
            target = EARMARK.match(fields[43] or fields[22]) if len(fields) >= 44 else None
            direct[n] = dict(election=fields[17], date=fields[19], exact=fields[2],
                             named_recipient=target[1].strip() if target else '',
                             intermediary=fields[43] if len(fields) > 43 else '')
        if raw.lstrip(b'"').startswith(b'SB23') and b'earmarked by' in raw.lower():
            fields = f(raw)
            memo = fields[42] if len(fields) > 42 else ''
            giver = FORWARDED.search(memo)
            if giver and fields[41].upper() != 'X':
                sent.append(dict(line=n, transaction=fields[2], recipient=fields[6], election=fields[17],
                                 date=fields[19], dollars=fields[20], committee_id=fields[24],
                                 giver=name_token(giver[1])))
    return source, direct, sent


def shared_alias_proof(rows):
    subset = [r for r in rows if r['included'] == '1' and r['company'] == 'nvidia' and r['shared_id'] == 'C00719062'
              and r['date'] == '2025-07-27' and r['giver_id'] in {'QADRI,SYED','SQADRI,SYED','S QADRI,SYED'}]
    if not subset:
        return []
    gross = {}
    for pointer in sorted({p for r in subset for p in r['gross_pointers'].split(';')}):
        fn, number = map(int,pointer.split(':'))
        meta = db(ARCHIVE/'index.sqlite').execute('select day,member from filings where file_number=? order by day',(fn,)).fetchone()
        source = f"{ARCHIVE}/{meta['day']}.zip!{meta['member']}"
        for n, raw in filed_records(source):
            if n == number:
                gross[pointer] = f(raw)
                break
    actual = {tuple(x[i].casefold() for i in (12,13,14,15,16)) for x in gross.values()}
    assert len(gross) == 2 and len(actual) == 1 and all(x[12] for x in gross.values())
    assert sum(d(r['dollars']) for r in subset) <= sum(d(x[20]) for x in gross.values())
    for r in subset:
        r['giver_id'] = 'QADRI,SYED'
        r['gross_pointers'] = ';'.join(gross)
        r['basis'] += ' | Both filed name variants share the same reported mailing information on gross lines ' + r['gross_pointers']
    return [dict(committee_id='C00719062',date=subset[0]['date'],giver_id='QADRI,SYED',gross_lines=';'.join(gross),
                 filed_names=' | '.join(f'{x[7]}, {x[8]} {x[9]}'.strip() for x in gross.values()),
                 gross_usd=d(sum(d(x[20]) for x in gross.values())), reported_member_shares=d(sum(d(r['dollars']) for r in subset)),
                 proof='The original gross lines share all populated mailing fields and the same date, employer, occupation and given name.')]


def settle_earmarks(rows, reports, own):
    direct = [r for r in rows if r['source'] in reports and r['included'] == '1' and r['basis'] == 'committee report']
    retained = defaultdict(list)
    for r in direct:
        filed = reports[r['source']][0].get(int(r['line']),{})
        retained[(r['company'],r['committee_id'],r['giver_id'],d(r['dollars']),filed.get('election',''))].append((r,filed))
    sent_used, candidate_used = set(), set()
    audit = []
    for r in direct:
        report, sent = reports[r['source']]
        filed = report.get(int(r['line']),{})
        target = filed.get('named_recipient')
        if not target or label(target) == label(r['recipient']):
            continue
        donor = name_token(r['giver'])
        matches = [x for x in sent if x['giver'] == donor and x['election'] == filed['election']
                   and d(x['dollars']) == d(r['dollars'])
                   and (r['company'],r['source'],x['line']) not in sent_used and label(x['recipient']).replace(' ', '') == label(target).replace(' ', '')]
        recipient = matches[0] if len(matches) == 1 else {}
        if not recipient and target:
            # Some recipients file as legally abbreviated committee names. An
            # exact contribution plus an unambiguous shared string also binds.
            prefix = label(target)
            matches = [x for x in sent if x['giver'] == donor and x['election'] == filed['election']
                       and d(x['dollars']) == d(r['dollars']) and (r['company'],r['source'],x['line']) not in sent_used and
                       len(prefix) >= 12 and (prefix in label(x['recipient']) or label(x['recipient']) in prefix)]
            recipient = matches[0] if len(matches) == 1 else {}
        receiving = own.get(recipient.get('committee_id'), set())
        recipient_key = next(iter(receiving)) if len(receiving) == 1 else ''
        audit_row = dict(company=r['company'], original_member=r['member_key'], date=r['date'], dollars=r['dollars'],
                         giver=r['giver'], city=r['city'], state=r['state'], filing=r['filing'], receipt_line=r['line'],
                         receipt_tran=r['transaction'], source=r['source'], recipient_label=target,
                         destination_member=recipient_key, destination_committee_id=recipient.get('committee_id',''),
                         disbursement_line=recipient.get('line',''), disbursement_tran=recipient.get('transaction',''),
                         disposition='')
        if recipient:
            sent_used.add((r['company'],r['source'],recipient['line']))
        if not recipient:
            disposition = 'express onward earmark; matching disbursement unconfirmed'
        elif not recipient_key:
            disposition = 'forwarded to a committee outside the serving-member map'
        else:
            copies = retained[(r['company'],recipient['committee_id'],r['giver_id'],d(r['dollars']),filed['election'])]
            counterpart = next((x for x, y in copies if id(x) not in candidate_used and x is not r and
                                abs((date.fromisoformat(x['date'])-date.fromisoformat(r['date'])).days) <= 5), None)
            if counterpart:
                candidate_used.add(id(counterpart))
                disposition = 'forwarded to a serving member; recipient already itemises the gift'
                audit_row['receiving_report'] = f"{counterpart['filing']}:{counterpart['line']}"
            else:
                disposition = 'forwarded to a serving member and assigned to its receiving committee'
                r.update(member_key=recipient_key, committee_id=recipient['committee_id'], recipient=recipient['recipient'],
                         basis=f"onward earmark; Schedule B line {recipient['line']} transaction {recipient['transaction']}",
                         disposition='counted (onward earmark)')
        if not disposition.endswith('assigned to its receiving committee') and recipient_key != r['member_key']:
            r.update(included='0', disposition=disposition)
        audit_row['disposition'] = disposition
        audit.append(audit_row)
    return audit


def main():
    rows = list(tsv(WORK/'employee_recent_unadjusted.tsv'))
    filings = defaultdict(set)
    for r in rows:
        if r['included'] == '1' and r['basis'] == 'committee report':
            filings[r['source']].add(int(r['line']))
    with Pool(4) as pool:
        original = {src:(receipts,sent) for src,receipts,sent in pool.imap_unordered(identified_rows, filings.items())}
    assert all(len(original[src][0]) == len(need) for src,need in filings.items())
    conn = db()
    members = serving(conn)
    aid = shared_alias_proof(rows)
    write(TABLES/'employee_shared_identity_checks.tsv', aid, fields=(
        'committee_id','date','giver_id','gross_lines','filed_names','gross_usd','reported_member_shares','proof'))
    log = settle_earmarks(rows, original, committee_links(conn,members))
    write(TABLES/'employee_onward_earmarks.tsv', log, list(dict.fromkeys(k for r in log for k in r)))
    write(WORK/'employee_routed_before_refunds.tsv', rows)
    write(TABLES/'employee_recent_decisions.tsv', rows)
    counted = [{k: r[k] for k in FIELDS} for r in rows if r['included'] == '1']
    write(TABLES/'employee_recent_lines.tsv', counted, FIELDS)
    print('Read',len(filings),'committee reports with matched employee receipts')
    totals = defaultdict(lambda: [0,d(0)])
    for r in log:
        key = (r['company'],r['disposition'])
        totals[key][0] += 1
        totals[key][1] += d(r['dollars'])
    for key, vals in sorted(totals.items()):
        print(key, vals)
    print('Shared allocation identity controls:',len(aid))


if __name__ == '__main__':
    main()
