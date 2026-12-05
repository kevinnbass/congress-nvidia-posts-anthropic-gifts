"""Compare both employer labels through the project ledger and saved primary FEC reports."""
import hashlib
import json
import os
from multiprocessing import get_context
from pathlib import Path
import re
import sys
import zipfile
from collections import defaultdict
from datetime import date
from functools import lru_cache
from itertools import chain

from common import ARCHIVE, ARCHIVE_THROUGH, DATA, FIELDS, M, TABLES, WORK, committee_links, d, db, evidence, iso, serving, tsv, write
from employer_rules import STEMS
from replay_patterns import PATTERNS, matches
from scan_conduits import CONDUITS

SIDES = tuple(PATTERNS)

from efile_extract import SUMMARY, _chains
import archive_ledger
import count
import shared

fd = count.fd
KIND = {'campaign': 'campaign committee', 'joint': 'joint fundraising committee', 'leadership': 'leadership PAC'}


def own_committees(conn, members):
    races = json.loads((M / 'races.json').read_bytes())
    crosswalk = committee_links(conn, members)
    shared_ids = {cid for key in members for cid in (races.get(key, {}).get('shared_joint') or [])}
    own = {key: {} for key in members}
    for r in conn.execute("select member_key,committee_id,role from race_committees where role in ('campaign','joint','leadership')"):
        key, cid, role = r
        if key not in own or cid in shared_ids or len(crosswalk[cid]) != 1:
            continue
        own[key][cid] = KIND[role]
    return own, shared_ids


def latest(rows):
    partitions = defaultdict(list)
    for r in rows:
        partitions[(r['filer_id'], r['base_form'])].append(r)
    return [group[-1] for (_, base), files in partitions.items()
            for group in _chains(files, base != 'F6')]


def index_rows(conn):
    return [dict(r) for r in conn.execute("""
        select file_number, day, member, filer_id, base_form, form_type, cov_from, cov_through,
               report_code, amend_flag, amends, name, usize
        from filings where base_form in ('F3','F3X','F6') and file_number is not null and day <= ?
        group by file_number having day=min(day) order by file_number
    """, (ARCHIVE_THROUGH,))]


def bind_index(rows):
    by_cid = defaultdict(list)
    for r in rows:
        by_cid[r['filer_id']].append(r)
    return by_cid


def reports(local_index, own_ids):
    selected = [r for cid in sorted(own_ids) for r in local_index.get(cid, [])
                if r['base_form'] in ('F3', 'F3X') and r['cov_through'] >= '20250101']
    return archive_ledger.configure(fd, own_ids, lambda: selected, latest)


def open_fields(meta, tags):
    pointer = ARCHIVE / f"{meta['day']}.zip"
    with zipfile.ZipFile(pointer) as archive, archive.open(meta['member']) as stream:
        for n, raw in enumerate(stream, 1):
            if raw.lstrip(b'"').startswith(tags):
                x = raw.decode('latin-1').rstrip('\r\n').split('\x1c')
                x[0] = x[0].strip('"')
                yield n, x


def notices_for(ids, by_cid):
    notices = []
    for cid in ids:
        for meta in latest(r for r in by_cid.get(cid, []) if r['base_form'] == 'F6'):
            for n, x in open_fields(meta, (b'F65',)):
                if len(x) < 20 or fd.g(x, 3) != 'IND':
                    continue
                if not filed_matches(fd.g(x, 18), fd.g(x, 19)):
                    continue
                notices.append(dict(committee_id=cid, file=meta['file_number'], line_no=n, tran=fd.g(x, 2),
                                    entity='IND', name=fd.person(x, 4), city=fd.g(x, 12), state=fd.g(x, 13),
                                    zip=fd.g(x, 14), date=fd.iso(fd.g(x, 16)), amount=fd.num(fd.g(x, 17)),
                                    employer=fd.g(x, 18), occupation=fd.g(x, 19)))
    return sorted(notices, key=lambda r: (-r['file'], r['line_no']))


def conduit_details(meta, n, x):
    target = re.search(r'\((C\d{8})\)', fd.g(x, 43)) or re.search(r'\((C\d{8})\)', fd.g(x, 22))
    # WinRed has used the recipient ID as a separate field. Require the earmark
    # line type when the purpose and memo do not themselves identify a recipient.
    if not target and x[0].strip('"').upper().startswith(('SA11AI', 'SA11AII')):
        target = re.fullmatch(r'(C\d{8})', fd.g(x, 25))
    if not target:
        return
    cid = meta['filer_id']
    return dict(conduit=CONDUITS[cid], conduit_id=cid, file=meta['file_number'], line=fd.g(x, 0),
                line_no=n, tran=fd.g(x, 2), back_ref=fd.g(x, 3), entity=fd.g(x, 5),
                name=fd.person(x, 6), city=fd.g(x, 14), state=fd.g(x, 15), zip=fd.g(x, 16),
                election=fd.g(x, 17), date=fd.iso(fd.g(x, 19)), amount=fd.num(fd.g(x, 20)),
                employer=fd.g(x, 23), occupation=fd.g(x, 24), donor_committee_id=fd.g(x, 25),
                memo_code=fd.g(x, 42), earmarked_for=target[1])


def conduit_lines(keep_ids):
    outgoing = defaultdict(list)
    seen = set()
    for meta in tsv(WORK / 'conduit_reports.tsv'):
        with (WORK / f"conduit-{meta['file_number']}.jsonl").open() as stream:
            next(stream)
            for line in stream:
                n, x = json.loads(line)
                row = conduit_details(meta, n, x)
                if not row or not row['date'] or row['earmarked_for'] not in keep_ids:
                    continue
                signature = tuple(row[column] for column in (
                    'conduit_id', 'earmarked_for', 'tran', 'back_ref', 'name', 'date', 'amount', 'election',
                    'employer', 'occupation', 'city', 'state', 'zip', 'line', 'memo_code'))
                if row['tran'] and signature in seen:
                    continue
                seen.add(signature)
                outgoing[row['earmarked_for']].append(row)
    for rows in outgoing.values():
        rows.sort(key=lambda x: (int(x['file']), int(x['line_no'])))
    return outgoing


def source_for(row, index):
    fn = int(row['filing'])
    r = index.get(fn)
    if r:
        return f"{ARCHIVE}/{r['day']}.zip!{r['member']}"
    return str(M / f"filings/{row['committee_id']}/{fn}.fec")


def as_evidence(side, row, index):
    return evidence(company=side, channel='employees', member_key=row['member'], date=row['date'],
                    dollars=row['amount'], gift=int(row['amount'] > 0), giver_id=count.pa.key(row['giver']),
                    giver=row['giver'], occupation=row['occupation'], city=row['city'], state=row['state'],
                    committee_id=row['committee_id'], recipient=row['committee'], filing=row['filing'],
                    line=row['line_no'], transaction=row['tran'], source=source_for(row, index),
                    basis=' | '.join(filter(None, (row['source'], row.get('note'), row.get('gross_pointers')))))


def included(row):
    return (row['kind'].startswith('counted') or row['kind'] == 'refund') and row['date'] >= '2025-01-01'


CANDIDATE = re.compile(
    '|'.join(re.escape(x) for x in STEMS if x not in ('ATT', 'AT&T', 'AT T', 'AT.', 'AT-'))
    + r'|\bAT[ &.\-]*T\b'
)


def filed_matches(employer, occupation):
    return matches(employer, occupation) if CANDIDATE.search((employer + ' | ' + occupation).upper()) else ()


def is_itemised(row):
    return (row['line'].startswith('SA11AI') and row['entity'] == 'IND' and row['memo_code'] != 'X'
            and row['date'] >= '2025-01-01')


class PreparedCommittee:
    """Index repeated lookups while passing each employer to the original ledger."""
    def __init__(self, records, conduit_donors):
        self.records = records
        self.by_employer = defaultdict(list)
        self.extras = []
        self.donor_index = defaultdict(list)
        self.index = {}
        self.itemised = defaultdict(lambda: [0, 0])
        for row in records['A']:
            if is_itemised(row):
                dollars = self.itemised[row['file']]
                dollars[0] += round(row['amount'] * 100)
                dollars[1] += int(row['amount'] > 0)
            modes = ()
            if row['entity'] == 'IND':
                modes = filed_matches(row['employer'], row['occupation'])
                if conduit_donors and (who := count.pa.key(row['name'])) in conduit_donors:
                    self.donor_index[who].append(row)
            for mode in modes:
                self.by_employer[mode].append(row)
            # Keep both special cases used by lines_for. Amodei rows can be
            # selected by its refund matcher before a company-labelled gift.
            name = (row['name'] + row['donor_committee']).upper()
            if row['donor_committee_id'] == count.fmm.ANTHROPAC or 'ANTHROPAC' in name or 'AMODEI' in row['name'].upper():
                self.extras.append(row)
            if modes:
                self.index[(row['file'], row['line_no'])] = row

        original = count.ra.WORD
        class AllEmployers:
            def search(self, text):
                return CANDIDATE.search(text) and any(p.search(text) for p in PATTERNS.values())
        count.ra.WORD = AllEmployers()
        try:
            # Pairing in resolve is independent of the label, which is used
            # solely to select returned legs after matching all filed parts.
            self.reattributions = defaultdict(list)
            if self.by_employer:
                for row in count.ra.resolve(records['A']):
                    for mode in filed_matches(row['employer'], row['occupation']):
                        self.reattributions[mode].append(row)
        finally:
            count.ra.WORD = original
        self.refunds = defaultdict(list)
        for row in records['B']:
            if row['line'].startswith(('SB20', 'SB28')) and row['memo_code'] != 'X':
                self.refunds[count.fmm.person(row['payee'])].append(row)
                self.index[('B', row['file'], row['line_no'])] = row

    def direct(self, mode, cid, kind):
        rows = sorted({id(r): r for r in self.by_employer[mode] + self.extras}.values(),
                      key=lambda r: (r['file'], r['line_no']))
        names = {count.fmm.person(r['name']) for r in rows + self.reattributions[mode]}
        refunds = sorted((b for name in names for b in self.refunds.get(name, ())),
                         key=lambda r: (r['file'], r['line_no']))
        projected = dict(self.records, A=rows, B=refunds)
        load, resolve = fd.load_committee, count.ra.resolve
        fd.load_committee = lambda key: projected if key == cid else load(key)
        count.ra.resolve = lambda _: self.reattributions[mode]
        try:
            return count.fmm.lines_for(cid, kind)
        finally:
            fd.load_committee, count.ra.resolve = load, resolve


RECENT_FIELDS = (*FIELDS, 'included', 'employer', 'disposition', 'shared_id', 'gross_pointers')
SUMMARY_FIELDS = ('member_key', 'committee_id', 'form', 'file', 'coverage_from', 'coverage_through',
                  'itemised_receipts', 'itemised_gifts', 'summary_itemised_individual_receipts', 'summary_total_receipts',
                  'source', 'cycle_period')
COVERAGE_FIELDS = ('member_key', 'committee_id', 'kind', 'name', 'report_count', 'coverage_from',
                   'coverage_through', 'latest_file', 'selected_files')


def tapped_summaries(summaries):
    numbered = fd.numbered

    def tap(path):
        form, lines = numbered(path)
        def records():
            for n, fields in lines:
                if n == 2:
                    base = 'F3X' if form.startswith('F3X') else 'F3' if form.startswith('F3') else ''
                    if base:
                        slots = SUMMARY[base]
                        summaries[int(path.stem)] = (base, fd.g(fields, slots['total_receipts_period']),
                                                     fd.g(fields, slots['individual_itemized_contributions_period']))
                yield n, fields
        return form, records()
    return numbered, tap


def member_task(key):
    checkpoint = MEMBER_CACHE / f'{key}.json'
    if checkpoint.exists():
        return key, 'cached'
    coms = OWN[key]
    conduits = list(chain.from_iterable(CONDUIT_BY_CID.get(cid, ()) for cid in coms))
    notices = notices_for(coms, BY_CID)
    summaries = {}
    numbered, fd.numbered = tapped_summaries(summaries)
    try:
        wanted = defaultdict(set)
        for row in conduits:
            wanted[row['earmarked_for']].add(count.pa.key(row['name']))
        prepared = {cid: PreparedCommittee(fd.load_committee(cid), wanted[cid]) for cid in coms}
        coverage = []
        for cid, recs in prepared.items():
            active = SELECTED[cid]
            for fn, info in active.items():
                base, total, itemised = summaries.get(fn, ('', '', ''))
                dollars, gifts = recs.itemised.get(fn, (0, 0))
                path = source_for(dict(filing=fn, committee_id=cid), BY_FILE)
                flag = ('yes' if info['frm'] >= '2025-01-01' and info['to'] <= iso(ARCHIVE_THROUGH)
                        else 'outside or crosses cycle start')
                coverage.append(dict(member_key=key, committee_id=cid, form=base, file=fn,
                                     coverage_from=info['frm'], coverage_through=info['to'],
                                     itemised_receipts=str(d(dollars / 100)), itemised_gifts=gifts,
                                     summary_itemised_individual_receipts=itemised, summary_total_receipts=total,
                                     source=path, cycle_period=flag))
        results = {}
        for side in SIDES:
            # The inherited receipt, conduit and notice rules run independently.
            # Prefilter already-labelled conduit and notice lists by this side.
            scoped_conduits = [e for e in conduits if PATTERNS[side].search((e['employer'] + ' | ' + e['occupation']).upper())]
            scoped_notices = [n for n in notices if PATTERNS[side].search((n['employer'] + ' | ' + n['occupation']).upper())]
            result = count.run(side, scoped_conduits, scoped_notices, keys=[key], clear_cache=False, prepared=prepared)
            results[side] = {field: result[field] for field in ('rows', 'memo')}
            for row in chain(*results[side].values()):
                row.pop('zip5', None)
        tmp = checkpoint.with_suffix('.pending')
        with tmp.open('w') as out:
            json.dump(dict(coverage=coverage, result=results), out, separators=(',', ':'))
        tmp.replace(checkpoint)
    finally:
        fd.numbered = numbered
        fd.load_committee.cache_clear()
    return key, 'scanned'


def recent():
    conn = db()
    members = serving(conn)
    global OWN, CONDUIT_BY_CID, BY_CID, BY_FILE, SELECTED, MEMBER_CACHE
    OWN, _ = own_committees(conn, members)
    owner_ids = {cid for values in OWN.values() for cid in values}
    index = index_rows(db(ARCHIVE / 'index.sqlite'))
    BY_CID = bind_index(index)
    BY_FILE = {r['file_number']: r for r in index}
    SELECTED = reports(BY_CID, owner_ids)
    ref = {(r['member_key'], r['committee_id']): r['selected_files']
           for r in tsv(DATA / 'controls/reference_committee_coverage.tsv')}
    ours = {(key, cid): ','.join(map(str, SELECTED[cid])) for key, coms in OWN.items() for cid in coms}
    assert ours == ref, ('reference member report selection differs',
                         [(k, ours.get(k), ref.get(k)) for k in ours.keys() | ref.keys()
                          if ours.get(k) != ref.get(k)][:10])
    CONDUIT_BY_CID = conduit_lines(owner_ids)
    count.OWN.update({k: list(v.items()) for k, v in OWN.items()})
    fingerprint_inputs = tuple(path.name for path in sorted(Path(__file__).parent.glob("*.py")))
    checksum = hashlib.sha256()
    for name in fingerprint_inputs:
        checksum.update(Path(__file__).with_name(name).read_bytes())
    for row in tsv(WORK / 'conduit_reports.tsv'):
        with (WORK / f"conduit-{row['file_number']}.jsonl").open() as stream:
            checksum.update(stream.readline().encode())
    checksum.update(Path(__file__).parents[1].joinpath("employer_rules.py").read_bytes())
    checksum.update(repr(sorted(ours.items())).encode())
    MEMBER_CACHE = WORK / ('members-' + checksum.hexdigest()[:16])
    MEMBER_CACHE.mkdir(exist_ok=True)
    weight = lambda key: sum(BY_FILE.get(n, {}).get('usize', 0) or 0 for cid in OWN[key] for n in SELECTED[cid])
    jobs = sorted(OWN, key=weight, reverse=True)
    print('Member reports and committees', sum(map(len, SELECTED.values())), len(owner_ids), flush=True)
    print('Member conduit candidates', sum(map(len, CONDUIT_BY_CID.values())), flush=True)
    with get_context('fork').Pool(4) as pool:
        completed = 0
        for key, status in pool.imap_unordered(member_task, jobs):
            completed += 1
            if completed <= 8 or completed % 50 == 0:
                print('Members replayed', completed, key, status, flush=True)
    res = {side: dict(rows=[], memo=[]) for side in SIDES}
    summaries = []
    for key in OWN:
        with (MEMBER_CACHE / f'{key}.json').open() as data:
            item = json.load(data)
        summaries.extend(item['coverage'])
        for side in SIDES:
            for field in ('rows', 'memo'):
                res[side][field].extend(item['result'][side][field])
    shared.B = ARCHIVE
    shared.latest = latest
    allocations, reports_read, candidates, over = shared.count_shared({'own': OWN, 'res': res},
                                                                        {str(k): v for k, v in BY_FILE.items()})
    write(TABLES / 'shared_allocation_cap_alerts.tsv',
          (dict(employer=side, committee_id=cid, filed_name_key=person, dollars_over=amount)
           for (side, cid, person), amount in sorted(over.items())),
          ('employer', 'committee_id', 'filed_name_key', 'dollars_over'))
    print('Shared allocations', candidates, 'memo candidates', len(reports_read), 'reports', len(over), 'cap alerts', flush=True)
    def recent_rows():
        for side in SIDES:
            for row in chain(res[side]['rows'], allocations[side], res[side]['memo']):
                if row['date'] >= '2025-01-01':
                    yield dict(as_evidence(side, row, BY_FILE), included=int(included(row)), employer=row['employer'],
                               disposition=row['kind'], shared_id=row.get('shared_id', ''),
                               gross_pointers=row.get('gross_pointers', ''))
    write(WORK / 'employee_recent_unadjusted.tsv', recent_rows(), RECENT_FIELDS)
    write(TABLES / 'fundraising_by_report.tsv', summaries, SUMMARY_FIELDS)
    write(TABLES / 'employee_committee_coverage.tsv',
          (dict(member_key=key, committee_id=cid, kind=kind,
                name=fd.committee_name(cid), report_count=len(SELECTED[cid]),
                coverage_from=min((r['frm'] for r in SELECTED[cid].values()), default=''),
                coverage_through=max((r['to'] for r in SELECTED[cid].values()), default=''),
                latest_file=next(reversed(SELECTED[cid]), ''), selected_files=ours[key, cid])
           for key, coms in OWN.items() for cid, kind in coms.items()), COVERAGE_FIELDS)
    print('Report-level fundraising inputs', len(summaries), flush=True)


if __name__ == '__main__':
    recent()
