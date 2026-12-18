"""Draws the six cards from the tables under record/ (paths in build/config.json, relative to the entry folder).
Run: python3 -I -B build/build_cards.py build/config.json <out folder>  -> hearing-1..6.html, cards_text.tsv, numbers.tsv, story.tsv
"""
import csv, datetime as dt, html, json, pathlib, re, sqlite3, sys

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
C = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
E = pathlib.Path(sys.argv[1]).resolve().parent.parent
P = lambda k: E / C[k]
LANE = P('speakers_dir')
CSS = P('css').read_text(encoding='utf-8')
BUILT = C['built']
VERSION = C['version']
esc = html.escape
NUM = []                                 # (card, what, value as printed, source)

def fact(card, what, value, source):
    NUM.append((card, what, str(value), source)); return value

def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def usd(v):
    v = float(v or 0); return f'${v:,.0f}' if abs(v - round(v)) < 0.005 else f'${v:,.2f}'

def mmss(s):
    s = int(round(float(s))); return f'{s // 60}:{s % 60:02d}'

MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def day(iso, year=True):
    y, m, d = (int(x) for x in iso.split('-')); return f'{MON[m - 1]} {d}' + (f', {y}' if year else '')

# ------------------------------------------------------------------ data
T = tsv(P('ties'))
SPK = [r for r in T if r['spoke'] == 'yes']
SILENT = [r for r in T if r['spoke'] != 'yes']
assert len(SPK) == C['n_spoke'] and len(SILENT) == C['n_silent'], (len(SPK), len(SILENT))
F = lambda r, k: float(r[k] or 0)
SHORT = {'vanhollen': 'Van Hollen', 'masto': 'Cortez Masto', 'bluntrochester': 'Blunt Rochester'}
def sn(r):
    return SHORT.get(r['member_key']) or r['senator'].split()[-1]
def ps(r):
    return f"{r['party']}-{r['state']}"
CH = (('E', 'employees_usd'), ('P', 'anthropac_usd'), ('L', 'lobbyist_usd'))
def anyside(r):
    return any(F(r, k) > 0 for _c, k in CH)
ANY = [r for r in SPK if anyside(r)]
NONE = [r for r in SPK if not anyside(r)]
EMP = sorted((r for r in SPK if F(r, 'employees_usd') > 0), key=lambda r: -F(r, 'employees_usd'))
BYTIME = sorted(SPK, key=lambda r: -F(r, 'senator_seconds'))
tot = {k: sum(F(r, k) for r in SPK) for _c, k in CH}
cnt = {k: sum(1 for r in SPK if F(r, k) > 0) for _c, k in CH}
assert abs(tot['employees_usd'] - sum(F(r, 'employees_usd') for r in EMP)) < 0.005
X = C['expect']
assert len(ANY) == X['any'] and [cnt[k] for _c, k in CH] == X['counts'], (len(ANY), cnt)
assert [round(tot[k], 2) for _c, k in CH] == X['totals'], tot
# control: a row set to zero must change the count and the sum
_ctl = [dict(r) for r in SPK]; _ctl[[sn(r) for r in SPK].index(sn(EMP[0]))]['employees_usd'] = '0'
assert sum(F(r, 'employees_usd') for r in _ctl) != tot['employees_usd']

db = sqlite3.connect(':memory:'); db.row_factory = sqlite3.Row
for _t, _s in json.loads(P('db_schema').read_text(encoding='utf-8')).items():
    db.execute(_s); _r = tsv(E / 'record' / 'db' / f'{_t}.tsv')
    if _r: db.executemany(f"insert into {_t} ({','.join(_r[0])}) values ({','.join('?' * len(_r[0]))})", [list(x.values()) for x in _r])
RANK = {r['key']: r for r in db.execute("select key, name, rank_counted, counted from rankings where chamber='S' and is_candidate=''")}
assert len(RANK) == 100
TOP4 = sorted((r for r in RANK.values() if int(r['rank_counted']) <= 4), key=lambda r: int(r['rank_counted']))
KEYS = {r['member_key'] for r in T}
TOP4_ON = [r for r in TOP4 if r['key'] in {x['member_key'] for x in SPK}]
TOP4_OFF = [r for r in TOP4 if r['key'] not in KEYS]

# the hearing's clock and length, and the witness's time, from the record's files
chk = (LANE / 'check.txt').read_text(encoding='utf-8')
m = re.search(r'elapsed (\d\d):(\d\d):(\d\d)', chk); ELAPSED = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
m = re.search(C['gavel_part_start'] + r' \((\d\d:\d\d:\d\d) EST\) to part \d+ end [\d:]+ \((\d\d:\d\d:\d\d) EST\)', chk); GAVEL_IN, GAVEL_OUT = m.group(1), m.group(2)
m = re.search(r'stretches, (\d\d):(\d\d):([\d.]+) through', chk); OFF0 = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
TURNS = tsv(LANE / 'turns.tsv')
WITNESS = sum(float(t['witness_seconds'] or 0) for t in TURNS)
def clock(offset):
    """Eastern clock time of an offset in the committee's webcast (hh:mm:ss[.fff])."""
    h, mi, s = offset.split(':'); sec = int(h) * 3600 + int(mi) * 60 + float(s) - OFF0
    t = dt.datetime.strptime(GAVEL_IN, '%H:%M:%S') + dt.timedelta(seconds=sec)
    return t
def ampm(t):
    return f"{(t.hour - 1) % 12 + 1}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'}"

# bills sent to Banking that Anthropic's lobbying reports name (the Banking pair set's table), and who among the 23 backs each
BILLS = tsv(P('bills'))
NAMED = [b for b in BILLS if int(b['reports_either'] or 0) > 0]
UNNAMED = [b for b in BILLS if int(b['reports_either'] or 0) == 0]
assert len(NAMED) == C['n_named_bills'] and len(UNNAMED) == C['n_unnamed_bills'], (len(NAMED), len(UNNAMED))
ORDER = {r['member_key']: i for i, r in enumerate(SPK)}
BACK = {}
for b in NAMED:
    rows = db.execute("select member_key, role from member_named_bills where bill = ?", (b['bill'],)).fetchall()
    BACK[b['bill']] = sorted(((r['member_key'], r['role']) for r in rows if r['member_key'] in ORDER), key=lambda x: (x[1] != 'sponsor', ORDER[x[0]]))
BACKERS = {k for v in BACK.values() for k, _ in v}
assert len(BACKERS) == X['backers'] and {b: len(v) for b, v in BACK.items()} == X['bill_backers'], {b: len(v) for b, v in BACK.items()}
NOBILL = [r for r in SPK if r['member_key'] not in BACKERS]
NAMED.sort(key=lambda b: -len(BACK[b['bill']]))
BYKEY = {r['member_key']: r for r in T}

# words said, and the exchange (both caption tracks)
TERMS = {r['term']: r for r in tsv(LANE / 'term_search.tsv')}
SEG = tsv(LANE / 'segments.tsv')
SENATE = ' '.join(' '.join(s['text'].split()) for s in SEG)
Q_KIM = C['quote_senator']
Q_HUANG = C['quote_witness']
for q in (Q_KIM, Q_HUANG):
    if not q:
        continue
    assert re.sub(r'\W+', ' ', q).upper().strip() in re.sub(r'\W+', ' ', SENATE).upper(), q        # the committee's captions carry the same words
assert re.sub(r'\W+', ' ', C['quote_control_false']).upper().strip() not in re.sub(r'\W+', ' ', SENATE).upper()                                    # control: the test can fail
assert re.sub(r'\W+', ' ', C['quote_control_false']).upper().strip() not in re.sub(r'\W+', ' ', SENATE).upper()
kim_seg = next(s for s in SEG if C['quote_senator_segment_key'] in ' '.join(s['text'].split())) if Q_KIM else None
til_men = next(r for r in tsv(LANE / 'mentions.tsv') if r['name_mentioned'] == 'Anthropic' and C['other_mention_speaker'] in r['speaker']) if C['other_mention_speaker'] else None
T_KIM = ampm(clock(kim_seg['start'])) if kim_seg else ''
T_TIL = ampm(clock(til_men['offset'])) if til_men else ''
KIM = BYKEY[C['quote_senator_key']] if C['quote_senator_key'] else None
TIES = {}
def ties_of(k):
    if k not in TIES:
        TIES[k] = {r['date']: r['text'] for r in db.execute("select date, text from ties where member_key=? and is_headline=0", (k,))}
    return TIES[k]
LETTER = db.execute("select date, text from ties where member_key=? and tag=? and text like ?", tuple(C['letter'])).fetchone() if C['letter'] else None
LQ = re.search(r'“([^”]+)”', LETTER['text']).group(1) if LETTER else ''
BILLREF = {b['short_title']: b for b in BILLS}
def cfgdate(spec):
    """'letter' | 'hearing' | 'bill:<short title>:<field of bills.tsv>' | an ISO date."""
    if spec == 'letter': return LETTER['date']
    if spec == 'hearing': return None
    if spec in ('reports:first', 'reports:last'):
        nb = {b['bill'] for b in NAMED}; R = [r['filed'] for r in tsv(P('reports_table')) if r['bill'] in nb]; assert {r['bill'] for r in tsv(P('reports_table'))} >= nb
        return min(R) if spec == 'reports:first' else max(R)
    if spec.startswith('bill:'):
        _b, t, fld = spec.split(':'); return BILLREF[t][fld]
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', spec), spec; return spec
def cfgday(spec):
    if spec == 'reports:range':
        a, b = cfgdate('reports:first'), cfgdate('reports:last'); return f'{day(a, a[:4] != b[:4])} to {day(b)}'
    d = cfgdate(spec); return C['hearing_date'] if d is None else day(d)
def cfgtext(t):
    return re.sub(r'\{plain:([^}]+)\}', lambda m: esc(BILLREF[m.group(1)]['plain']), t)
def run_check(chk):
    kind, *a = chk
    if kind == 'backs':                 # [member_key, role, bill short title]
        assert (a[0], a[1]) in BACK[BILLREF[a[2]]['bill']], chk
    elif kind == 'tie_has':             # [member_key, date spec, text that must be in that dated row, or '']
        d = cfgdate(a[1]); t = ties_of(a[0]); assert d in t and a[2] in t[d], chk
    elif kind == 'letter_has':          # [text]
        assert a[0] in LQ, chk
    else:
        raise SystemExit(f'unknown check {chk}')

FAIR = '<b>A person’s gift is that person’s own money; employer as filed. A record shows dates and amounts, not a motive.</b>'
N = 6
CARDS, STORY = [], []

def page(i, kicker, head, sub, body, srcs):
    foot = f'{FAIR}<br>Sources: {srcs}' + (' ' + C['foot_tail'] if C.get('foot_tail') else f' {VERSION.capitalize()}, built {BUILT}{C["foot_tail"]}')
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
            f'<div class="mast"><span>{C["mast"]}</span><span class="pg">{i} / {N}</span></div>'
            f'<div class="ph"><div class="k">{esc(kicker)}</div><h2>{head}</h2></div><div class="sub">{sub}</div>'
            f'{body}<div class="foot">{foot}</div></body></html>')

EXTRA = """
.sub{font-size:11.6px;color:#4A4843;line-height:1.42;margin-top:7px}
.dais{display:grid;grid-template-columns:repeat(5,1fr);gap:5px;margin-top:13px}
.seat{border:1px solid #E9C9BB;border-radius:6px;padding:5px 6px 6px;background:#F8ECE6}
.seat.off{background:#FFFFFF;border:1px dashed #A9A396}
.seat .o{font-size:7.6px;color:#77736A;font-weight:600;letter-spacing:.3px}
.seat .nm{font-size:10.2px;font-weight:700;line-height:1.12;margin-top:1px;min-height:23px}
.seat.off .nm{color:#4A4843}
.sqs{display:flex;gap:2px;margin-top:3px}
.sq{width:12px;height:12px;border-radius:2.5px;font-size:7.4px;font-weight:700;line-height:10.5px;text-align:center;border:1px solid #D9D4C7;color:#C9C3B5;background:#fff}
.sq.f{background:#C96442;border-color:#C96442;color:#fff}
.key{font-size:9.6px;color:#4A4843;line-height:1.45;margin-top:8px}
.key .sq{display:inline-block;vertical-align:-2px;margin:0 2px 0 6px} .key .sq:first-child{margin-left:0}
.tri{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:9px;margin-top:13px}
.tri .t{border-top:2px solid #C96442;padding-top:5px}
.tri .v{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20px;letter-spacing:-.4px;line-height:1.1}
.tri .d{font-size:10px;color:#4A4843;line-height:1.3;margin-top:2px}
.br{display:grid;grid-template-columns:112px 1fr 58px 26px;gap:0 6px;align-items:center;padding:3px 0;font-size:10.8px}
.br .n{font-weight:600;white-space:nowrap} .br .n span{color:#77736A;font-weight:400;font-size:8.8px;margin-left:3px}
.br .b{height:10px;background:#EEEBE2;border-radius:2px;overflow:hidden} .br .b i{display:block;height:100%;background:#C96442;border-radius:2px}
.br.top .b i{background:#9A3E20} .br.top .n,.br.top .v{color:#9A3E20}
.br .v{text-align:right;font-weight:700} .br .r{text-align:right;color:#77736A;font-weight:600;font-size:9.6px} .br.top .r{color:#9A3E20;font-weight:700}
.brh{display:grid;grid-template-columns:112px 1fr 58px 26px;gap:0 6px;font-size:7.8px;letter-spacing:.8px;text-transform:uppercase;color:#77736A;font-weight:700;padding:0 0 4px}
.brh span:nth-child(n+3){text-align:right}
.tm{display:grid;grid-template-columns:126px 1fr 32px 44px 52px;gap:0 5px;align-items:center;padding:2.7px 0;font-size:10.6px}
.tm .n{font-weight:600;white-space:nowrap} .tm .n span{color:#77736A;font-weight:400;font-size:8.8px;margin-left:3px}
.tm .b{height:10px;background:#EEEBE2;border-radius:2px;overflow:hidden} .tm .b i{display:block;height:100%;background:#3B4A5E;border-radius:2px}
.tm .t{text-align:right;font-weight:700} .tm .sqs{margin-top:0;justify-content:flex-end} .tm .v{text-align:right;font-weight:600;color:#9A3E20;font-size:10px}
.tm .v.z{color:#77736A;font-weight:400}
.tm.zero .n{color:#141413} .tm.zero{background:#F3F1EA;border-radius:3px;margin:0 -4px;padding-left:4px;padding-right:4px}
.tmh{display:grid;grid-template-columns:126px 1fr 32px 44px 52px;gap:0 5px;font-size:7.8px;letter-spacing:.8px;text-transform:uppercase;color:#77736A;font-weight:700;padding:0 0 4px}
.tmh span:nth-child(n+3){text-align:right}
.cut{border-top:1.5px dashed #A9A396;margin:3px 0 3px;position:relative}
.bill{padding:8px 0 8px;border-top:1px solid #EEEBE2} .bill:first-of-type{border-top:0;padding-top:0}
.bill .bt{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.bill .bn{font-size:12.6px;font-weight:700;line-height:1.25} .bill .bn span{font-weight:400;color:#77736A;font-size:10.4px}
.bill .bc{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:18px;color:#9A3E20;white-space:nowrap}
.bill .bc span{font-family:'Inter',system-ui,sans-serif;font-size:8.8px;color:#77736A;font-weight:600;margin-left:3px}
.bill .bp{font-size:10.6px;color:#4A4843;line-height:1.35;margin-top:1px}
.pips{display:flex;gap:2px;margin:5px 0 4px} .pips i{display:block;width:13px;height:8px;border-radius:2px;background:#EEEBE2} .pips i.f{background:#C96442} .pips i.s{background:#9A3E20}
.bill .bw{font-size:10.6px;line-height:1.4} .bill .bw b{color:#9A3E20}
.wd{display:grid;grid-template-columns:74px 1fr 34px;gap:0 7px;align-items:center;padding:2.6px 0;font-size:11px}
.wd .n{font-weight:600} .wd .b{height:10px;background:#EEEBE2;border-radius:2px;overflow:hidden} .wd .b i{display:block;height:100%;background:#3B4A5E;border-radius:2px}
.wd.a .b i{background:#C96442} .wd.a .n,.wd.a .v{color:#9A3E20} .wd .v{text-align:right;font-weight:700}
.ex{margin-top:11px;border-left:3px solid #C96442;padding:1px 0 1px 11px}
.ex .w{font-size:9.2px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;margin-top:8px} .ex .w:first-child{margin-top:0}
.ex .q{font-family:'Noto Serif',Georgia,serif;font-size:13.4px;line-height:1.36;margin-top:2px}
.ex .q.h{font-weight:700;font-size:15.5px}
"""

def squares(r):
    return '<div class="sqs">' + ''.join(f'<div class="sq{" f" if F(r, k) > 0 else ""}">{c}</div>' for c, k in CH) + '</div>'

LEG = ('<div class="key"><span class="sq f">E</span>people who list Anthropic as their employer <span class="sq f">P</span>Anthropic’s PAC '
       '<span class="sq f">L</span>' + C.get('legend_lobbyists', 'lobbyists named on Anthropic’s lobbying filings') + '. Filled: money on record.</div>')

# ------------------------------------------------------------------ card 1: the panel
def card1():
    n_any, n_spk = fact(1, 'speakers with money in any of the three channels', len(ANY), 'hearing_ties.tsv'), fact(1, 'senators who spoke', len(SPK), 'hearing_ties.tsv')
    seats = ''.join(f'<div class="seat{"" if anyside(r) else " off"}"><div class="o">{i} · {ps(r)}</div><div class="nm">{esc(sn(r))}</div>{squares(r)}</div>'
                    for i, r in enumerate(SPK, 1))
    tri = ''.join(f'<div class="t"><div class="v">{usd(fact(1, lab + ": total", tot[k], "hearing_ties.tsv"))}</div><div class="d">{lab}<br>to {fact(1, lab + ": senators", cnt[k], "hearing_ties.tsv")} of the {n_spk}</div></div>'
                  for lab, k in (('from people who list Anthropic as their employer', 'employees_usd'), ('from Anthropic’s PAC', 'anthropac_usd'), (C.get('sum_lobbyists', 'from lobbyists named on its filings'), 'lobbyist_usd')))
    none = ', '.join(sn(r) for r in NONE)
    s = SILENT[0] if SILENT else None
    body = (f'<div class="dais">{seats}</div>{LEG}<div class="tri">{tri}</div>'
            f'<ul class="pts"><li><b>None from any of the three:</b> {esc(none)}.</li>'
            + (f'<li><b>{C["card1_why"]}</b> ' + C['card1_letter_line'].format(date=day(LETTER['date']), quote=esc(LQ)) + '</li>' if LETTER else '') + '</ul>'
            + f'<div class="note">Seats in order of first speaking. ' + (f'The {len(T)}{"th" if 10 <= len(T) % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(len(T) % 10, "th")} member, {esc(s["senator"])} ({ps(s)}), did not speak.' if len(SILENT) == 1 else f'{len(SILENT)} members did not speak: {esc(", ".join(r["senator"] + " (" + ps(r) + ")" for r in SILENT))}.' if SILENT else f'All {len(T)} members spoke.') + '</div>')
    head = f'{n_any} of the {n_spk} senators who questioned {C["witness_role"]} have money from Anthropic’s side'
    sub = C['card1_sub']
    STORY.append((1, head, f'{n_any} of {n_spk}: the breadth. The seats show who, by channel; three totals shown apart.', 'the lead: the largest true fact of the set', C['story1_rows']))
    return page(1, 'The panel', esc(head), sub, body, C['card1_source'])

# ------------------------------------------------------------------ card 2: the money, ranked
def card2():
    mx = F(EMP[0], 'employees_usd')
    rows = ''.join(f'<div class="br{" top" if int(r["rank_of_100"]) <= 4 else ""}"><div class="n">{esc(sn(r))}<span>{ps(r)}</span></div><div class="b"><i style="width:{100 * F(r, "employees_usd") / mx:.1f}%"></i></div>'
                   f'<div class="v">{usd(fact(2, sn(r) + ": employees", F(r, "employees_usd"), "hearing_ties.tsv (rankings.tsv counted)"))}</div><div class="r">#{fact(2, sn(r) + ": rank", r["rank_of_100"], "rankings.tsv rank_counted")}</div></div>' for r in EMP)
    ranks = [int(r['rank_counted']) for r in TOP4_ON]
    words = {0: 'None', 1: 'One', 2: 'Two', 3: 'Three', 4: 'All four'}
    head = f'{words[len(ranks)]} of the Senate’s four largest recipients of Anthropic employees’ money sat on the panel'
    noemp = ', '.join(sn(r) for r in SPK if F(r, 'employees_usd') == 0)
    off = '; '.join(f"the Senate’s #{r['rank_counted']}, {r['name']}, is not on the committee" for r in TOP4_OFF)
    body = (f'<div class="box"><div class="brh"><span>Senator</span><span>Gifts from people who list Anthropic as employer</span><span></span><span>Rank</span></div>{rows}</div>'
            f'<div class="note"><b>{" and ".join([", ".join(sn(BYKEY[r["key"]]) + " #" + r["rank_counted"] for r in TOP4_ON)])}</b> of all 100 senators; {off}. '
            f'{fact(2, "speakers with employees gifts", len(EMP), "hearing_ties.tsv")} of the {len(SPK)} who spoke have such gifts, {usd(tot["employees_usd"])} in all. None on record: {esc(noemp)}.</div>')
    sub = 'Each senator who spoke, by gifts from people who list Anthropic as their employer, with the rank among all 100 senators.'
    STORY.append((2, head, C['story2_point'], 'card 1 said how many; this says how much and who', 'hearing_ties.tsv; rankings.tsv'))
    return page(2, 'The money', esc(head), sub, body, C.get('card2_source') or ('FEC reports of each senator’s campaign, leadership PAC and joint fundraising committees on file at the record’s build of ' + C['record_built'] + '.'))

# ------------------------------------------------------------------ card 3: the microphone
def card3():
    mx = F(BYTIME[0], 'senator_seconds')
    def row(r):
        z = not anyside(r)
        e = F(r, 'employees_usd')
        return (f'<div class="tm{" zero" if z else ""}"><div class="n">{esc(sn(r))}<span>{ps(r)}</span></div><div class="b"><i style="width:{100 * F(r, "senator_seconds") / mx:.1f}%"></i></div>'
                f'<div class="t">{fact(3, sn(r) + ": spoke", mmss(r["senator_seconds"]), "record/speakers/speakers.tsv")}</div>{squares(r)}<div class="v{"" if e else " z"}">{usd(e) if e else "none"}</div></div>')
    top = BYTIME[:C.get('card3_top', 4)]
    nz = [r for r in top if not anyside(r)]
    rows = ''.join(row(r) for r in top) + '<div class="cut"></div>' + ''.join(row(r) for r in BYTIME[len(top):])
    if C.get('card3_head'):
        A = C['card3_assert']
        assert [r['member_key'] for r in BYTIME[:2]] == A['longest'], [r['member_key'] for r in BYTIME[:3]]
        assert F(BYTIME[1], 'senator_seconds') - F(BYTIME[2], 'senator_seconds') > A['gap_seconds'], (BYTIME[1]['senator_seconds'], BYTIME[2]['senator_seconds'])
        assert not anyside(BYKEY[A['longest'][1]]), A['longest'][1]
        fe = F(BYKEY[A['longest'][0]], 'employees_usd'); assert fe > 0
        head = C['card3_head'].format(first_emp=usd(fact(3, sn(BYKEY[A['longest'][0]]) + ': employees (headline)', fe, 'hearing_ties.tsv')))
    else:
        words = {1: 'one has', 2: 'two have', 3: 'three have', 4: 'all four have'}
        head = f'Of the four who spoke longest, {words[len(nz)]} no money from Anthropic’s side'
    big = [BYKEY[r['key']] for r in TOP4_ON]
    body = (f'<div class="box"><div class="tmh"><span>Senator</span><span>Time speaking</span><span></span><span></span><span>Employees</span></div>{rows}</div>{LEG}'
            f'<div class="note"><b>{", ".join(sn(r) + " " + mmss(r["senator_seconds"]) for r in top)}.</b> {C["card3_roles"]}'
            f' The largest recipients: {", ".join(sn(r) + " (#" + r["rank_of_100"] + ") " + mmss(r["senator_seconds"]) for r in big)}. '
            f'{C["witness_short"]} spoke {fact(3, "witness minutes", round(WITNESS / 60), "turns.tsv witness_seconds")} minutes of the hearing’s {fact(3, "hearing length", f"{ELAPSED // 3600} hours {round(ELAPSED % 3600 / 60)} minutes", "check.txt elapsed")}.</div>')
    sub = f'Each senator’s own speaking time, added up from the committee’s captions. {C["witness_short"]}’s answers are not counted. Grey rows: no money from any of the three.'
    STORY.append((3, head, C['story3_point'], 'the natural next question after the amounts', 'record/speakers/speakers.tsv, turns.tsv; hearing_ties.tsv'))
    return page(3, 'The microphone', esc(head), sub, body, 'the committee’s webcast captions, each caption assigned to a speaker and summed by script; C-SPAN’s transcript for the cross-check.')

# ------------------------------------------------------------------ card 4: the bills
def card4():
    NW = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][len(NAMED)]
    n_back = fact(4, f'speakers backing at least one of the {NW} bills', len(BACKERS), 'member_named_bills; record/bills.tsv')
    out = ''
    for b in NAMED:
        bk = BACK[b['bill']]
        have = {k for k, _ in bk}
        pips = ''.join(f'<i class="{"s" if (r["member_key"], "sponsor") in bk else "f" if r["member_key"] in have else ""}"></i>' for r in SPK)
        names = ', '.join((f'<b>{esc(sn(BYKEY[k]))} (sponsor)</b>' if role == 'sponsor' else esc(sn(BYKEY[k]))) for k, role in bk)
        title = b['short_title'].replace('Multilateral Alignment of Technology Controls on Hardware (MATCH) Act', 'MATCH Act')
        out += (f'<div class="bill"><div class="bt"><div class="bn">{esc(title)} <span>{b["bill"]}</span></div><div class="bc">{fact(4, b["bill"] + f": backers among the {len(SPK)}", len(bk), "member_named_bills")}<span>of {len(SPK)}</span></div></div>'
                f'<div class="bp">{esc(b["plain"][0].upper() + b["plain"][1:])}. Lobbying reports filed for Anthropic that name it: {fact(4, b["bill"] + ": Anthropic reports", b["reports_either"], "record/bills.tsv reports_either")}, the first filed {day(b["first_filed_either"])}.</div>'
                f'<div class="pips">{pips}</div><div class="bw">{names}</div></div>')
    head = C.get('card4_lead', 'Anthropic’s lobbying reports name') + f' {NW} bills sent to this committee. {n_back} of the {len(SPK)} back at least one'
    un = '; '.join(f'{b["short_title"]} ({b["bill"]})' for b in UNNAMED)
    body = (f'<div class="box">{out}</div>'
            f'<div class="note">One mark a senator, in order of speaking; dark: the sponsor. None of the {NW}: {esc(", ".join(sn(r) for r in NOBILL))}. '
            f'{C["card4_unnamed_words"]} {C.get("card4_unnamed_tail", "are in none of Anthropic’s reports")}: {esc(un)}. <b>A lobbying report names a bill, not a position.</b></div>')
    sub = C['card4_sub']
    STORY.append((4, head, C['story4_point'], 'from money and minutes to the subject of the hearing', 'record/bills.tsv; member_named_bills'))
    return page(4, 'The bills before the committee', esc(head), sub, body, C['card4_source'])

# ------------------------------------------------------------------ card 5: what was said
def card5():
    words = [tuple(x) for x in C['card5_words']]
    mx = max(int(TERMS[w]['senate_hits']) for w, _ in words) or 1
    wd = ''.join(f'<div class="wd{" a" if a else ""}"><div class="n">{w}</div><div class="b"><i style="width:{100 * int(TERMS[w]["senate_hits"]) / mx:.1f}%"></i></div>'
                 f'<div class="v">{fact(5, w + ": times said (committee captions)", TERMS[w]["senate_hits"], "term_search.tsv senate_hits")}</div></div>' for w, a in words)
    n_a = int(TERMS['Anthropic']['senate_hits'])
    assert n_a == C['anthropic_hits'] and int(TERMS['Anthropic']['cspan_hits']) == C['anthropic_hits']
    hrs = round(ELAPSED / 3600)
    head = C['card5_head'].format(hours=['', 'one hour', 'two hours', 'three hours', 'four hours'][hrs], n=n_a)
    feed = ''.join(f'<li{" class=\"anth\"" if a else ""}><div class="d">{cfgday(d)}</div><div class="x">{cfgtext(t)}</div></li>' for d, t, a in C['card5_feed'])
    for chk in C['card5_checks']:
        run_check(chk)
    ex = ''
    if Q_KIM:
        ex += f'<div class="w">{C["quote_senator_label"]}, about {T_KIM} Eastern</div><div class="q">“… {esc(Q_KIM)}”</div>'
    if Q_HUANG:
        ex += f'<div class="w">{C["witness_name"]}</div><div class="q h">“{esc(Q_HUANG[0].upper() + Q_HUANG[1:].replace("anthropic", "Anthropic"))}”</div>'
    if C.get('card5_plain'):
        ex += f'<div class="q h">{C["card5_plain"]}</div>'
    note = ''
    if KIM is not None:
        note += C['card5_record_note'].format(emp=usd(fact(5, sn(KIM) + ": employees", F(KIM, "employees_usd"), "hearing_ties.tsv")), people=KIM["employees_people"],
                                              lob=usd(fact(5, sn(KIM) + ": lobbyists", F(KIM, "lobbyist_usd"), "hearing_ties.tsv")), gifts=KIM["lobbyist_gifts"])
    if til_men is not None:
        note += C["card5_other_mention"].format(time=T_TIL) + ' '
    if C['no_hit_words']:
        note += f'Not said once: {", ".join(C["no_hit_words"])}.'
    body = (f'<div class="box"><div class="sec">Times each name was said, by the committee’s captions</div>{wd}</div>'
            + (f'<div class="ex">{ex}</div>' if ex else '')
            + (f'<div class="box"><div class="sec">{C["card5_feed_title"]}</div><ul class="feed">{feed}</ul></div>' if feed else '')
            + f'<div class="note">{note.rstrip()}</div>')
    for w in C['no_hit_words']:
        assert int(TERMS[w]['senate_hits']) == 0 and int(TERMS[w]['cspan_hits']) == 0, w
    sub = re.sub(r'\{([A-Za-z]+)\}', lambda m: str(fact(5, m.group(1) + ': times said (committee captions), sub-line', TERMS[m.group(1)]['senate_hits'], 'term_search.tsv senate_hits')), C['card5_sub'])
    if C.get('card5_prior'):
        pr = C['card5_prior']; prt = {r['term']: r for r in tsv(E / pr['term_search'])}
        assert int(prt[pr['term']]['senate_hits']) == pr['value'] and pr['printed'] in sub, pr
        fact(5, pr['what'], pr['printed'], pr['source'])
    STORY.append((5, head, C['story5_point'], 'after the record, the room itself', C['story5_rows']))
    return page(5, 'What was said', esc(head), sub, body, C['card5_source'])

def not_here():
    if not C.get('senators_table'):
        return C['card6_not_here']
    S = tsv(P('senators_table')); assert len(S) == 100
    rest = [r for r in S if r['member_key'] not in KEYS]
    assert len(rest) == 100 - len(T) and all(r['on_senate_banking'] != 'yes' for r in rest)
    anyr = [r for r in rest if any(float(r[k] or 0) > 0 for k in ('employees_usd', 'pac_usd', 'lobbyists_usd'))]
    assert len(anyr) == X['rest_any'] and len(rest) == X['rest_n'], (len(anyr), len(rest))
    assert len(anyr) == sum(1 for r in rest if r['any_of_the_three'] == 'yes')          # two readings of the same table agree
    return C['card6_not_here'].format(rest_any=fact(6, 'senators not on the committee with money on any of the three lines', len(anyr), 'record/senators_corrected.tsv'),
                                      rest_n=fact(6, 'senators not on the committee', len(rest), 'record/senators_corrected.tsv'))

# ------------------------------------------------------------------ card 6: how made
def card6():
    head = 'How these cards were made, and what is not here'
    body = ('<div class="box"><div class="lim">'
            '<b>Who spoke, and for how long.</b> The committee’s own webcast captions, each caption assigned to a speaker and added up by script. '
            f'Checked against C-SPAN’s transcript: the same {len(SPK)} speakers in the same order; {C["card6_crosscheck"]} '
            f'Called to order {ampm(dt.datetime.strptime(GAVEL_IN, "%H:%M:%S"))}, adjourned {ampm(dt.datetime.strptime(GAVEL_OUT, "%H:%M:%S"))} Eastern. Captions are uncorrected; a time is caption time, good to some seconds.<br><br>'
            '<b>The money.</b> ' + (C.get('card6_money') or ('From the FEC reports of each senator’s campaign, leadership PAC and joint fundraising committees on file at the record’s build of ' + C['record_built'] + '.')) + ' '
            'Employees: the giver’s employer is filed as Anthropic. PAC: Anthropic’s PAC, from its own reports. Lobbyists: named on a lobbying filing for Anthropic in the quarter of the gift; they have other clients. '
            'The three are shown apart and never added together.<br><br>'
            '<b>Not here.</b> ' + not_here() + ' '
            'Party committees and outside groups are not on these cards. The captions do not show who attended without speaking.<br><br>'
            '<b>Standing.</b> ' + C['card6_standing'] +
            '</div></div>')
    sub = 'Every figure on these cards is read by script from the tables named here.'
    STORY.append((6, head, 'sources, method, limits', 'the record completes the set', 'README.md; record/speakers/check.txt'))
    return page(6, 'Sources and limits', esc(head), sub, body, 'as on each card. Tables, captions and the build script are kept with the project’s record.')

def main(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    pages = [card1(), card2(), card3(), card4(), card5(), card6()]
    assert len(pages) == N
    jobs, text = [], []
    for i, p in enumerate(pages, 1):
        for w in C.get('nowrap', []):
            p = p.replace(w, f'<span style="white-space:nowrap">{w}</span>')
        (out / f'hearing-{i}.html').write_text(p, encoding='utf-8')
        jobs.append(dict(html=str(out / f'hearing-{i}.html'), png=str(out / f'hearing-{i}.png'), width=430, height=None, scale=3))
        body = re.sub(r'<style>.*?</style>', ' ', p, flags=re.S)
        text.append((i, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body))).strip()))
    (out / 'jobs.json').write_text(json.dumps(jobs, indent=1), encoding='utf-8')
    for name, head, rows in (('cards_text.tsv', ('card', 'text'), text), ('numbers.tsv', ('card', 'what', 'printed', 'source'), NUM),
                             ('story.tsv', ('card', 'headline', 'the_one_point', 'why_it_follows', 'rows'), STORY)):
        with open(out / name, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(head); w.writerows(rows)
    print(f'cards: {N}; numbers registered: {len(NUM)}; with money from any channel: {len(ANY)} of {len(SPK)}; backers of a named bill: {len(BACKERS)}; '
          f'Kim {T_KIM}, Tillis {T_TIL}; witness {WITNESS / 60:.1f} min; elapsed {ELAPSED} s')
    for _i, h, *_ in STORY: print('  ', _i, h)
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[2]))
