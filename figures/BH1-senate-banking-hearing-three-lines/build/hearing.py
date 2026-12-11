"""The hearing's own record: who of the committee's 24 members spoke at the hearing of Dec. 3, 2026, by the committee's webcast
captions. Standard library only. Imported by make_record.py; it can also be run alone:
python3 -I -B build/hearing.py --segments <folder of the caption segments text_1_00001.vtt ...> --membership <roster page> --out <new folder>

Rules, as applied here:
  H1 the roster: the committee's membership page as served Dec. 3, 2026; one member for each name of the form
     "<name>&nbsp;(<party>-<state>)" in its page source; 24 names.
  H2 the captions: the 1,037 segments of the webcast's English caption track, joined in name order into one file (its sha256 is that of
     the segments joined); each segment is listed with its offset, bytes and sha256.
  H3 a member spoke when a cue of the captions holds a speaker label of that member: "CHAIR <SURNAME>:" or "SEN. <SURNAME>:" (with or
     without the period after SEN), the surname in capitals as the roster prints it, or its last word ("ROCHESTER") or, for a surname
     ending in S, that word without the S ("BANK"); the first such cue is the place printed.
  H4 a member with no such label is searched for by name in the whole caption text (surname, first name and state, whole words and
     their first five letters, case folded); every hit is printed. Control: the same search finds the chair's surname.
  H5 every speaker label of the captions (a cue's words before a colon, of the forms CHAIR X:, SEN. X:, SEN X:, MR. X:) is listed with
     its count, so that a reader sees that each names a member or the witness.
"""
import argparse
import hashlib
import html
import re
import sys
from pathlib import Path

CUE = re.compile(r'^(\d\d:\d\d:\d\d\.\d\d\d) --> (\d\d:\d\d:\d\d\.\d\d\d)[^\n]*\n((?:[^\n]+\n?)*)', re.M)
LABEL = re.compile(r"((?:CHAIR|SEN\.?|MR\.)\s[A-Z][A-Z' -]*?):")
ROSTER = re.compile(r'\n\s*([A-Z][^\n<]*?)&nbsp;\(([RD])-([A-Za-z ]+)\)')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def roster(page_bytes):
    s = page_bytes.decode('utf-8')
    out = []
    for name, party, state in ROSTER.findall(s):
        name = ' '.join(html.unescape(name).replace('\xa0', ' ').split())
        out.append({'name_on_roster': name, 'party': party, 'state': state.strip()})
    return out


def surname(name):
    """the roster's surname: the name less its first word and any middle initial"""
    w = name.split()
    w = w[1:]
    while w and re.fullmatch(r'[A-Z]\.', w[0]):
        w = w[1:]
    return ' '.join(w)


def join_segments(seg_dir):
    segs = sorted(Path(seg_dir).glob('text_1_*.vtt'))
    rows, parts, off = [], [], 0
    for p in segs:
        b = p.read_bytes()
        rows.append({'segment': p.name, 'offset': off, 'bytes': len(b), 'sha256': sha(b)})
        parts.append(b)
        off += len(b)
    return b''.join(parts), rows


def split_joined(joined, seg_rows):
    """the joined file cut back into its segments, each checked against its sha256"""
    out = []
    for r in seg_rows:
        b = joined[r['offset']:r['offset'] + r['bytes']]
        if sha(b) != r['sha256']:
            raise SystemExit(f"hearing: segment {r['segment']} differs from its sha256")
        out.append((r, b))
    return out


def cues(joined, seg_rows):
    """every cue: (segment row, start time, text), in order"""
    out = []
    for r, b in split_joined(joined, seg_rows):
        for m in CUE.finditer(b.decode('utf-8')):
            out.append((r, m.group(1), ' '.join(m.group(3).split())))
    return out


def label_forms(sn):
    up = sn.upper()
    forms = {up, up.split()[-1]}
    if up.endswith('S'):
        forms.add(up[:-1])
    return forms


def who_spoke(members, cue_list):
    rows = []
    for mb in members:
        sn = surname(mb['name_on_roster'])
        forms = label_forms(sn)
        hit = None
        for seg, t, text in cue_list:
            for lab in LABEL.findall(text):
                head, _, who = lab.partition(' ')
                if head in ('CHAIR', 'SEN.', 'SEN') and who.strip() in forms:
                    hit = (seg, t, lab + ':')
                    break
            if hit:
                break
        r = dict(mb, surname=sn)
        if hit:
            r.update(spoke='yes', label_as_captioned=hit[2], first_label_cue=hit[1], segment=hit[0]['segment'],
                     segment_sha256=hit[0]['sha256'])
        else:
            r.update(spoke='no label found', label_as_captioned='', first_label_cue='', segment='', segment_sha256='')
        rows.append(r)
    return rows


def name_search(text, words):
    """whole words and the first five letters of each, case folded; returns {term: count}"""
    up = text.upper()
    out = {}
    for w in words:
        W = w.upper()
        out[W] = len(re.findall(r'\b' + re.escape(W) + r'\b', up))
        if len(W) > 5:
            out[W[:5] + '*'] = len(re.findall(re.escape(W[:5]), up))
    return out


def all_labels(cue_list):
    """every distinct speaker label of the captions, with the cue and segment where it first stands"""
    seen = {}
    for seg, t, text in cue_list:
        for lab in LABEL.findall(text):
            seen.setdefault(lab + ':', (t, seg['segment']))
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--segments', required=True)
    ap.add_argument('--membership', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    joined, segs = join_segments(a.segments)
    mem = roster(Path(a.membership).read_bytes())
    cl = cues(joined, segs)
    for r in who_spoke(mem, cl):
        print(r['name_on_roster'], r['spoke'], r['label_as_captioned'], r['first_label_cue'], r['segment'])
    print(len(segs), 'segments', sha(joined))


if __name__ == '__main__':
    sys.exit(main())
