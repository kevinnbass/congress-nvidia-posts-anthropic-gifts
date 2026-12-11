"""Writes the record of the card: record/hearing/ (the hearing's own record, held whole), record/who_spoke.tsv (the committee's 24
members, with the place in the captions where each of the 23 who spoke first carries a speaker label), record/cut/ (the input tables:
the money cut, byte for byte), the tables made from them, and record.tsv (every value the card and its texts print, each row with the sha256
of every file it was read from).
Standard library only. Usage:
python3 -I -B build/make_record.py (--segments <folder of text_1_00001.vtt ...> | --joined <joined file> --segments-table <its table>)
    --membership <roster page> --hearing-page <hearing page> --cut <folder of the input tables> --out <new folder>
Writes only into the new folder (refused when it exists) and removes nothing. The rules of the hearing's record are in
build/hearing.py; the rules of the money are in build/money.py."""
import argparse
import html
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hearing  # noqa: E402
import money  # noqa: E402


def wtsv(p, header, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\t'.join(header) + '\n' + ''.join('\t'.join(str(r.get(h, '')) for h in header) + '\n' for r in rows), encoding='utf-8')


def make_hearing(seg_dir, membership, hearing_page, out):
    H = out / 'record' / 'hearing'
    H.mkdir(parents=True)
    if isinstance(seg_dir, tuple):
        joined = Path(seg_dir[0]).read_bytes()
        segs = [{'segment': r['segment'], 'offset': int(r['offset']), 'bytes': int(r['bytes']), 'sha256': r['sha256']}
                for r in money.tsv(seg_dir[1])]
        hearing.split_joined(joined, segs)
    else:
        joined, segs = hearing.join_segments(seg_dir)
    (H / 'webcast_captions_text_1.vtt').write_bytes(joined)
    wtsv(H / 'webcast_caption_segments.tsv', ['segment', 'offset', 'bytes', 'sha256'], segs)
    shutil.copyfile(membership, H / 'committee_membership_page.html')
    shutil.copyfile(hearing_page, H / 'committee_hearing_page.html')
    cap_sha = hearing.sha(joined)
    mem_sha = hearing.sha(Path(membership).read_bytes())
    cl = hearing.cues(joined, segs)
    members = hearing.roster(Path(membership).read_bytes())
    ws = hearing.who_spoke(members, cl)
    spoke = sorted([w for w in ws if w['spoke'] == 'yes'], key=lambda w: w['first_label_cue'])
    rest = [w for w in ws if w['spoke'] != 'yes']
    for i, w in enumerate(spoke + rest, 1):
        w['order'] = i if w['spoke'] == 'yes' else ''
        w['roster_sha256'] = mem_sha
        w['captions_sha256'] = cap_sha
    labs = hearing.all_labels(cl)
    wtsv(H / 'caption_speaker_labels.tsv', ['label_as_captioned', 'first_cue', 'segment', 'captions_sha256'],
         [{'label_as_captioned': k, 'first_cue': v[0], 'segment': v[1], 'captions_sha256': cap_sha}
          for k, v in sorted(labs.items(), key=lambda x: x[1])])
    nos = [w for w in ws if w['spoke'] != 'yes']
    search = []
    for w in nos:
        first = w['name_on_roster'].split()[0]
        terms = [w['surname'], first, w['state']]
        for term, n in hearing.name_search(joined.decode('utf-8'), terms).items():
            search.append({'member': w['name_on_roster'], 'term': term, 'hits_in_captions': n, 'kind': 'search', 'captions_sha256': cap_sha})
        for c in [x for x in ws if x['label_as_captioned'].startswith('CHAIR')]:
            for term, n in hearing.name_search(joined.decode('utf-8'), [c['surname']]).items():
                search.append({'member': c['name_on_roster'], 'term': term, 'hits_in_captions': n, 'kind': 'control (the chair)',
                               'captions_sha256': cap_sha})
    wtsv(H / 'name_search_of_the_member_with_no_label.tsv', ['member', 'term', 'hits_in_captions', 'kind', 'captions_sha256'], search)
    hp = Path(hearing_page).read_bytes().decode('utf-8')
    return {'ws': spoke + rest, 'labels': labs, 'search': search, 'cap_sha': cap_sha, 'mem_sha': mem_sha,
            'hp_sha': hearing.sha(hp.encode('utf-8')), 'segments': len(segs), 'hearing_page': hp}


def hearing_rows(h):
    text = html.unescape(re.sub(r'<[^>]*>', ' ', h['hearing_page']))
    m = re.search(r'The witness will be:\s*Mr\.\s*([A-Z][a-z]+ [A-Z][a-z]+)', text)
    d = re.search(r'Date:\s*([A-Z][a-z]+day, [A-Z][a-z]+ \d{1,2}, \d{4})', text)
    if not m or not d:
        sys.exit('make_record: the hearing page does not print the witness or the date in the form read here')
    nos = [s for s in h['search'] if s['kind'] == 'search']
    ctl = [s for s in h['search'] if s['kind'] != 'search']
    page, cap, both = h['hp_sha'], h['cap_sha'], f'{h["cap_sha"]} | {h["mem_sha"]}'
    return [f'H.date\t{d.group(1)}\tthe date of the hearing, as its page prints it\trecord/hearing/committee_hearing_page.html\t{page}',
            f'H.witness\t{m.group(1)}\tthe witness, as the page prints the name\trecord/hearing/committee_hearing_page.html\t{page}',
            f'H.segments\t{h["segments"]}\tsegments of the webcast caption track\trecord/hearing/webcast_caption_segments.tsv\t{cap}',
            f'H.labels\t{len(h["labels"])}\tdistinct speaker labels in the captions\trecord/hearing/caption_speaker_labels.tsv\t{cap}',
            f'H.search_hits\t{sum(int(s["hits_in_captions"]) for s in nos)}\thits of the name search for the member with no label\t'
            f'record/hearing/name_search_of_the_member_with_no_label.tsv\t{both}',
            f'H.control_hits\t{sum(int(s["hits_in_captions"]) for s in ctl)}\thits of the same search for the chair\t'
            f'record/hearing/name_search_of_the_member_with_no_label.tsv\t{both}']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--segments', help='a folder of the caption segments as fetched')
    ap.add_argument('--joined', help='or: the segments joined (record/hearing/webcast_captions_text_1.vtt) ...')
    ap.add_argument('--segments-table', help='... with its table of segments (record/hearing/webcast_caption_segments.tsv)')
    ap.add_argument('--membership', required=True)
    ap.add_argument('--hearing-page', required=True)
    ap.add_argument('--cut', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    out.mkdir(parents=True)
    if bool(a.segments) == bool(a.joined and a.segments_table):
        sys.exit('make_record: give --segments, or --joined with --segments-table')
    h = make_hearing(a.segments or (a.joined, a.segments_table), a.membership, a.hearing_page, out)
    V, rec = money.make(Path(a.cut), out, h)
    rec += hearing_rows(h)
    (out / 'record.tsv').write_text('\n'.join(rec) + '\n', encoding='utf-8')
    print(f'make_record: done ({h["segments"]} caption segments; {sum(1 for w in h["ws"] if w["spoke"] == "yes")} of {len(h["ws"])} '
          f'members with a speaker label)')


if __name__ == '__main__':
    main()
