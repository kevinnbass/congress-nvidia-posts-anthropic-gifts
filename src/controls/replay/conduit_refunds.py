"""Check member filing refunds against included conduit and uncovered-notice gifts."""
from collections import Counter, defaultdict
from functools import cache
from multiprocessing import Pool
from pathlib import Path
import re

from common import ARCHIVE, FIELDS, M, TABLES, WORK, d, db, iso, tsv, write
from employees import count, fd
from replay_patterns import PATTERNS
from reconcile_employee import f, filed_records

BASIS = ('counted (conduit)', 'counted (notice)')


def match_name(name):
    return count.pa.key(name)


def scan(task):
    cid, reports, names = task
    refunds = []
    for fn, source in reports:
        for n, raw in filed_records(source):
            if not raw.lstrip(b'"').startswith((b'SB20', b'SB28')):
                continue
            x = f(raw)
            if len(x) < 42 or x[5] != 'IND' or x[41].upper() == 'X':
                continue
            giver = fd.person(x, 6)
            person = match_name(giver)
            if person not in names:
                continue
            day = iso(x[19])
            if day < '2025-01-01' or not d(x[20]):
                continue
            refunds.append(dict(committee_id=cid, date=day, dollars=d(x[20]), filing=fn, line=n,
                                name=giver, transaction=x[2], source=source, person=person,
                                election=x[17], record_type=x[0]))
    return refunds


@cache
def documented_refund_receipt(row_filing, row_line, committee):
    idx = db(ARCHIVE/'index.sqlite')
    meta = idx.execute('select day,member from filings where file_number=? order by day',(row_filing,)).fetchone()
    path = f"{ARCHIVE}/{meta['day']}.zip!{meta['member']}" if meta else str(M/f'filings/{committee}/{row_filing}.fec')
    for line, raw in filed_records(path):
        if line == int(row_line):
            x = f(raw)
            if 'REFUND' in ' '.join((x[22],x[43])).upper():
                return x[17], d(x[20]), match_name(fd.person(x,6))


def proof_match(receipt, refund):
    k = re.search(r"committee's own line (\d+):(\d+)", receipt['basis'])
    if not k:
        return False
    pair = documented_refund_receipt(k[1],k[2],receipt['committee_id'])
    return bool(pair and pair[0] == refund['election'] and pair[1] == d(refund['dollars']) and pair[2] == refund['person'])


def date_partial_refunds(rows):
    gifts = defaultdict(list)
    for r in rows:
        if r['included']=='1' and int(r['gift']) and r['transaction']:
            gifts[(r['company'],r['committee_id'],r['transaction'])].append(r)
    for r in rows:
        if r['disposition']!='refund':
            continue
        m = re.search(r'partial refund of tran (\S+)',r['basis'])
        options = gifts[(r['company'],r['committee_id'],m[1])] if m else []
        if len(options)==1:
            original = options[0]
            r['basis'] += f" | refund date {r['date']}; applied to original receipt {original['filing']}:{original['line']}"
            r['date'] = original['date']


def resolve(rows, observed):
    audit, adjustments = [], []
    groups = defaultdict(list)
    for r in rows:
        groups[(r['company'],r['committee_id'],match_name(r['giver']))].append(r)
    for ref in sorted(observed,key=lambda x:(x['date'],int(x['filing']),x['line'])):
        for side in PATTERNS:
            all_gifts = groups[(side,ref['committee_id'],ref['person'])]
            qualifying = [(r, abs(d(r['dollars']))) for r in all_gifts if r['date'] <= ref['date']
                          and r['included']=='1' and int(r['gift']) and r['disposition'] in BASIS]
            if not qualifying:
                continue
            keys = {(r['filing'],r['line']) for r,_ in qualifying}
            if any((r['disposition']=='refunded (not counted)' and f"refunded {ref['date']}" in r['basis']
                    or r['disposition']=='refund' and (r['filing'],r['line'])==(str(ref['filing']),str(ref['line'])))
                   for r in all_gifts):
                status = 'already applied by member-committee ledger'
            else:
                exact = [r for r, dollars in qualifying if dollars == ref['dollars']]
                other = [r for r in all_gifts if r['included']=='1' and r['date']<=ref['date']
                         and r['disposition'] not in BASIS and d(r['dollars']) >= ref['dollars']]
                proven = [r for r in exact if proof_match(r,ref)]
                if (len(exact) == 1 and not other) or len(proven)==1:
                    gift = (proven or exact)[0]
                    gift['gift'] = '0'
                    gift['basis'] += f" | full refund file {ref['filing']} line {ref['line']} on {ref['date']}"
                    adjustments.append(dict(gift, dollars=str(-ref['dollars']), filing=str(ref['filing']),
                                            line=str(ref['line']), transaction=ref['transaction'], source=ref['source'],
                                            basis=f"refund dated {ref['date']}, offsets receipt file {gift['filing']} line {gift['line']}",
                                            disposition='refund of conduit or notice'))
                    status = ('recipient receipt explicitly marks the refund; full refund applied' if proven else
                              'matched one exact conduit or notice gift; full refund applied')
                else:
                    status = 'refund cannot uniquely bind to any conduit or notice gift on file'
            audit.append(dict(company=side, **ref, candidate_gift_lines=';'.join(f'{a}:{b}' for a,b in sorted(keys)),
                              disposition=status))
    return audit, adjustments


def main():
    incoming = WORK/'employee_routed_before_refunds.tsv'
    rows = list(tsv(incoming))
    names, reports_by_cid = defaultdict(set), defaultdict(set)
    for r in rows:
        if r['included'] == '1' and r['disposition'] in BASIS:
            names[r['committee_id']].add(match_name(r['giver']))
    for r in tsv(TABLES/'employee_committee_coverage.tsv'):
        if r['committee_id'] in names:
            reports_by_cid[r['committee_id']].update(filter(None,r['selected_files'].split(',')))
    index = {str(r['file_number']): r for r in db(ARCHIVE/'index.sqlite').execute(
        'select file_number,day,member from filings where file_number is not null group by file_number having day=min(day)')}
    tasks = []
    for cid, wanted in reports_by_cid.items():
        files = []
        for fn in sorted(wanted):
            loc = index.get(fn)
            if loc:
                source = f"{ARCHIVE}/{loc['day']}.zip!{loc['member']}"
            else:
                source = str(M / f'filings/{cid}/{fn}.fec')
                if not Path(source).is_file():
                    continue
            files.append((fn,source))
        tasks.append((cid,files,names[cid]))

    checkpoint = WORK/'conduit_refund_observed.tsv'
    if checkpoint.exists():
        observed = [dict(r, line=int(r['line']), dollars=d(r['dollars'])) for r in tsv(checkpoint)]
    else:
        with Pool(4) as pool:
            observed = [r for hits in pool.imap_unordered(scan,tasks) for r in hits]
        write(checkpoint, observed, fields=('committee_id','date','dollars','filing','line','name','transaction',
                                           'source','person','election','record_type'))
    date_partial_refunds(rows)
    audit, adjustment = resolve(rows, observed)
    write(TABLES/'employee_conduit_refund_checks.tsv', audit, fields=(
        'company','committee_id','date','dollars','filing','line','name','transaction','source','person','election',
        'record_type','candidate_gift_lines','disposition'))
    write(TABLES/'employee_recent_decisions.tsv', rows + adjustment)
    projected = [{k:r[k] for k in FIELDS} for r in rows+adjustment if r['included']=='1']
    write(TABLES/'employee_recent_lines.tsv', projected, FIELDS)
    print(len(tasks), 'committees with a conduit or uncovered-notice gift; ',
          sum(len(x[1]) for x in tasks), 'selected reports checked for matching refunds')
    print(len(observed), 'refund lines with a reported giving name')
    print(Counter(r['disposition'] for r in audit))
    print('Matched refund totals:', {side:sum(d(x['dollars']) for x in adjustment if x['company']==side)
                                    for side in ('anthropic','nvidia')})


if __name__ == '__main__':
    main()
