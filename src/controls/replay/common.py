"""Read the frozen serving roster and write evidence and totals to the output folder."""
import csv
import os
import sqlite3
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from subprocess import check_output

HERE = Path(os.environ["CONTROL_REPLAY_OUTPUT"])
M = Path(os.environ["CONTROL_REPLAY_FILINGS"])
ARCHIVE = Path(os.environ["CONTROL_REPLAY_ARCHIVE"])
DATA = Path(__file__).resolve().parents[3] / "data"
ARCHIVE_THROUGH = "20261203"
TABLES = HERE / 'tables'
WORK = HERE / 'work'
SIDES = ('anthropic', 'nvidia')
WINDOWS = {'since_2026': '2026-01-01', 'since_2025': '2025-01-01', 'all_on_file': '0000-01-01'}
csv.field_size_limit(64 << 20)


def db(path=M / 'members.sqlite'):
    conn = sqlite3.connect(f'file:{path}?mode=ro&immutable=1', uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def tsv(path):
    with Path(path).open(encoding='utf-8', newline='') as stream:
        yield from csv.DictReader(stream, delimiter='\t')


def write(path, rows, fields=None):
    rows = list(rows)
    path = Path(path)
    tmp = path.with_name(path.name + '.pending')
    with tmp.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fields or list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def serving(conn):
    return {r['member_key']: dict(r) for r in conn.execute(
        """select m.member_key, m.bioguide, m.name, m.chamber, m.state, m.party,
                  m.fec_candidate_ids, r.counted, r.gifts, r.people
           from members m join rankings r using(member_key)
           where r.serving=1 order by m.member_key""")}


def committee_links(conn, members):
    links = defaultdict(set)
    for r in conn.execute("select member_key, committee_id from race_committees where role in ('campaign','joint','leadership')"):
        if r['member_key'] in members:
            links[r['committee_id']].add(r['member_key'])
    return links


def d(value):
    return Decimal(str(value or 0)).quantize(Decimal('.01'))


def iso(value):
    value = str(value or '')
    return f'{value[:4]}-{value[4:6]}-{value[6:8]}' if len(value) == 8 and value.isdigit() else value


def timestamp():
    return check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def marker(name):
    (HERE / name).write_text(timestamp() + '\n')


FIELDS = ('company', 'channel', 'member_key', 'date', 'dollars', 'gift', 'giver_id', 'giver',
          'occupation', 'city', 'state', 'registrant', 'committee_id', 'recipient', 'filing', 'line',
          'transaction', 'source', 'basis')


def evidence(**kwargs):
    row = dict.fromkeys(FIELDS, '')
    row["gift"] = 1
    row.update(kwargs)
    row['dollars'] = d(row['dollars'])
    return row


def stats(rows):
    rows = list(rows)
    gifts = [r for r in rows if int(r['gift'])]
    return dict(dollars=d(sum(d(r['dollars']) for r in rows)), gifts=len(gifts),
                members=len({r['member_key'] for r in gifts if r['member_key']}),
                givers_or_lobbyists=len({r['giver_id'] for r in gifts if r['giver_id']}),
                registrants=len({r['registrant'] for r in gifts if r['registrant']}),
                first_date=min((r['date'] for r in gifts), default=''),
                last_date=max((r['date'] for r in gifts), default=''))


def summarize(rows, channel, coverage, basis, controls):
    return [dict(company=side, channel=channel, window=label,
                 **stats(r for r in rows if r['company'] == side and r['date'] >= start),
                 on_file_through=coverage[side], basis=basis[side], control=controls[side])
            for label, start in WINDOWS.items() for side in SIDES]
