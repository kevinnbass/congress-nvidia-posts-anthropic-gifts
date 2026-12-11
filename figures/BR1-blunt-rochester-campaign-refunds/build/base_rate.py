"""The base rate of the card, counted from the saved FEC electronic filings of every committee in record/base_rate_committees.tsv.
Rules (stated once; LIMITS.md repeats the rules word for word, and build/check.py tests that it does):
  R1 a line of a giver who lists Anthropic: a Schedule A line (form type beginning SA) whose employer cell (field 24 of the line,
     index 23), with spaces at its ends removed and in capitals, BEGINS WITH the word ANTHROPIC, and whose last-name cell is not empty;
     the giver is the pair (last name, first name) in capitals, per committee;
  R2 a refund line: a Schedule B line whose form type is SB20A, SB20B, SB20C, SB28A, SB28B or SB28C, whose last-name cell is not
     empty; it is a refund to such a giver when its (last name, first name) in capitals is a giver of R1 at the same committee;
     a refund line standing in a report and again in its amendment is counted once (key: transaction id, date, amount);
  R3 a whole gift refunded: a giver of R1 at a committee whose refunds there (R2, one per transaction id) add up to all of the
     giver's receipts there (R1 lines, one per transaction id, memo lines aside: memo code X).
Usage: python3 -I -B build/base_rate.py --filings <folder holding <committee id>/<filing number>.fec> --out <new folder>
       [--committees record/base_rate_committees.tsv]
Writes five tables into the new folder (it refuses a folder that exists) and removes nothing. Reads only."""
import argparse
import collections
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FS = '\x1c'
REF = re.compile(r'SB(20|28)[ABC]$')


def money(v):
    try:
        return round(float(v or 0), 2)
    except ValueError:
        return 0.0


def anth(cell):
    return cell.strip().upper().startswith('ANTHROPIC')


def read_file(p):
    h = hashlib.sha256()
    out = []
    with open(p, 'rb') as fh:
        for n, raw in enumerate(fh, 1):
            h.update(raw)
            out.append((n, raw))
    return h.hexdigest(), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--filings', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--committees', default=str(HERE.parent / 'record' / 'base_rate_committees.tsv'))
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'refused: {out} exists')
    ids = [ln.split('\t')[0] for ln in Path(a.committees).read_text(encoding='utf-8').splitlines()[1:] if ln.strip()]
    root = Path(a.filings)
    files_rows, com_rows, ref_rows, whole_rows = [], [], [], []
    for cid in ids:
        d = root / cid
        files = sorted(d.glob('*.fec')) if d.is_dir() else []
        givers = collections.defaultdict(dict)    # giver -> tid -> (amount, memo code)
        anth_lines = 0
        refunds = []
        name = ''
        for p in files:
            sha, lines = read_file(p)
            files_rows.append((cid, p.stem, str(p.stat().st_size), sha))
            for n, raw in lines:
                c = raw.decode('utf-8', errors='replace').rstrip('\r\n').split(FS)
                if n == 2 and not name and len(c) > 2:
                    name = c[2]
                if c[0].startswith('SA') and len(c) > 24 and anth(c[23]) and c[7]:
                    anth_lines += 1
                    givers[(c[7].upper(), c[8].upper())][c[2]] = (money(c[20]), c[42] if len(c) > 42 else '')
                elif REF.match(c[0]) and len(c) > 22 and c[7]:
                    refunds.append((p.stem, n, c[0], c[2], c[7].upper(), c[8].upper(), c[19], money(c[20]), c[22]))
        seen, found = set(), []
        for r in refunds:
            if (r[4], r[5]) in givers and (r[3], r[6], r[7]) not in seen:
                seen.add((r[3], r[6], r[7]))
                found.append(r)
        whole = 0
        refunded_by = collections.defaultdict(dict)
        for r in found:
            refunded_by[(r[4], r[5])][r[3]] = r[7]
        for g in sorted(refunded_by):
            rec = round(sum(v[0] for v in givers[g].values() if v[1] != 'X'), 2)
            ref = round(sum(refunded_by[g].values()), 2)
            is_whole = 'yes' if abs(rec - ref) < 0.005 and ref > 0 else 'no'
            whole += is_whole == 'yes'
            reps = sorted({r[0] for r in found if (r[4], r[5]) == g})
            whole_rows.append((cid, f'{g[0]}, {g[1]}', f'{rec:.2f}', f'{ref:.2f}', is_whole, ';'.join(reps)))
        for r in sorted(found, key=lambda r: (r[6], r[4], r[3])):
            ref_rows.append((cid, r[0], str(r[1]), r[2], r[3], f'{r[4]}, {r[5]}', r[6], f'{r[7]:.2f}', r[8]))
        com_rows.append((cid, name, str(len(files)), str(anth_lines), str(len(givers)), str(len(found)),
                         f'{sum(r[7] for r in found):.2f}', str(whole)))
    out.mkdir(parents=True)

    def w(fn, head, rows):
        with open(out / fn, 'w', encoding='utf-8') as f:
            f.write('\t'.join(head) + '\n')
            for r in rows:
                assert len(r) == len(head), (fn, r)
                f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
    w('base_rate_files_read.tsv', ['committee_id', 'filing_number', 'bytes', 'sha256'], files_rows)
    w('base_rate_by_committee.tsv', ['committee_id', 'name_on_the_cover', 'filings_read', 'lines_of_givers_who_list_anthropic',
      'givers_who_list_anthropic', 'refund_lines_to_such_givers', 'refund_usd', 'givers_with_the_whole_gift_refunded'], com_rows)
    w('base_rate_refund_lines.tsv', ['committee_id', 'filing_number', 'line_number_in_the_filing', 'form_type', 'transaction_id',
      'payee_as_filed', 'date', 'amount', 'purpose_as_filed'], ref_rows)
    w('base_rate_whole_gifts.tsv', ['committee_id', 'giver_as_filed', 'received_usd', 'refunded_usd', 'whole_gift_refunded',
      'filings_holding_the_refund_lines'], whole_rows)
    with_g = [r for r in com_rows if int(r[4]) > 0]
    with_ref = [r for r in com_rows if int(r[5]) > 0]
    five = [r for r in com_rows if int(r[7]) >= 5]
    summ = [('committees_listed', str(len(ids))), ('committees_with_saved_filings', str(sum(1 for r in com_rows if int(r[2]) > 0))),
            ('filings_read', str(len(files_rows))), ('bytes_read', str(sum(int(r[2]) for r in files_rows))),
            ('committees_with_a_giver_who_lists_anthropic', str(len(with_g))),
            ('givers_who_list_anthropic_counted_per_committee', str(sum(int(r[4]) for r in com_rows))),
            ('committees_with_a_refund_line_to_such_a_giver', str(len(with_ref))),
            ('refund_lines_to_such_givers', str(sum(int(r[5]) for r in com_rows))),
            ('refund_usd_to_such_givers', f'{sum(float(r[6]) for r in com_rows):.2f}'),
            ('givers_with_the_whole_gift_refunded', str(sum(int(r[7]) for r in com_rows))),
            ('committees_with_a_whole_gift_refunded', str(sum(1 for r in com_rows if int(r[7]) > 0))),
            ('committees_with_five_or_more_whole_gifts_refunded', str(len(five))),
            ('those_committees', ';'.join(r[0] for r in five))]
    w('base_rate_summary.tsv', ['item', 'value'], summ)
    for k, v in summ:
        print(f'{k}\t{v}')


if __name__ == '__main__':
    main()
