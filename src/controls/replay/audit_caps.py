"""Read the small set of shared-JFC cap alerts against saved gross earmarks."""
import json
from collections import defaultdict
from datetime import date

from common import TABLES, WORK, d, tsv, write
from employees import conduit_details, count, filed_matches

FIELDS = ('employer', 'committee_id', 'filed_name_key', 'allocation_dollars', 'allocation_date',
          'allocation_filing', 'allocation_line', 'gross_conduit_dollars', 'gross_conduit_date',
          'gross_conduit_filing', 'gross_conduit_line', 'day_gap', 'disposition')


def main():
    alerts = list(tsv(TABLES/'shared_allocation_cap_alerts.tsv'))
    controls = {(r['employer'], r['committee_id'], r['filed_name_key']) for r in alerts if r['employer'] != 'nvidia'}
    source = {(cid, name): employer for employer, cid, name in controls}
    first_names = [key.split(',')[1].split()[0] for _, _, key in controls]
    gross, taken = defaultdict(dict), set()
    for report in tsv(WORK/'conduit_reports.tsv'):
        with (WORK/f"conduit-{report['file_number']}.jsonl").open() as stream:
            next(stream)
            for raw in stream:
                upper = raw.upper()
                if not any(name in upper for name in first_names):
                    continue
                n, fields = json.loads(raw)
                row = conduit_details(report, n, fields)
                if not row or not row['date'] or not row['amount'] > 0:
                    continue
                cid, name = row['earmarked_for'], count.pa.key(row['name'])
                employer = source.get((cid, name))
                if employer in filed_matches(row['employer'], row['occupation']):
                    # A transaction plus filed date and amount identifies the
                    # gross receipt in case a conduit repeated it across reports.
                    signature = (row['conduit_id'], row['tran'] or (row['file'], n), row['date'], row['amount'])
                    gross[employer,cid,name].setdefault(signature, row)

    rows = []
    candidates = (r for r in tsv(TABLES/'employee_recent_decisions.tsv')
                  if r['included'] == '1' and r['disposition'] == 'counted (shared allocation)'
                  and (r['company'], r['shared_id'], r['giver_id']) in controls)
    for r in sorted(candidates, key=lambda a: (a['date'], int(a['filing']), int(a['line']))):
        key = r['company'], r['shared_id'], r['giver_id']
        eligible = []
        for signature, item in gross[key].items():
            gap = abs((date.fromisoformat(item['date']) - date.fromisoformat(r['date'])).days)
            if d(item['amount']) == d(r['dollars']) and gap <= 16 and (*key, signature) not in taken:
                eligible.append((gap, signature, item))
        eligible.sort(key=lambda item: item[0])
        proof = {}
        if eligible and (len(eligible) == 1 or eligible[0][0] < eligible[1][0]):
            gap, signature, match = eligible[0]
            taken.add((*key, signature))
            proof = dict(gross_conduit_dollars=d(match['amount']), gross_conduit_date=match['date'],
                         gross_conduit_filing=match['file'], gross_conduit_line=match['line_no'], day_gap=gap)
            disposition = 'Separate same-name, employer, committee and amount gross earmark on file'
        else:
            disposition = 'No unique nearby same-amount gross earmark on file'
        rows.append(dict(employer=key[0], committee_id=key[1], filed_name_key=key[2], allocation_dollars=r['dollars'],
                         allocation_date=r['date'], allocation_filing=r['filing'], allocation_line=r['line'],
                         disposition=disposition, **proof))
    write(TABLES/'control_shared_cap_dispositions.tsv', rows, FIELDS)
    covered = {(r['employer'],r['committee_id'],r['filed_name_key']) for r in rows if r.get('gross_conduit_filing')}
    print('Control employer shared-cap alerts with a gross-archive readback:', len(covered), '/', len(controls))
    print('Allocated rows with separate conduit evidence:', sum(bool(r.get('gross_conduit_filing')) for r in rows), '/', len(rows))


if __name__ == '__main__':
    main()
