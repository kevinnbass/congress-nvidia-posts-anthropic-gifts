#!/usr/bin/env python3
"""The calendars: draws calendar.html (all members on TV) and twelve.html (the candidates for Congress with bills on file, for a post) from tables/windows.tsv,
nothing typed but words.   python3 -I -B build/make_picture.py [OUTPUT_FOLDER]
Each PNG is its page photographed by Chromium at 1200 pixels, twice as fine: build/photo.py."""
import csv, datetime as dt, html, os, sys
MONEY = 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. No filing found says whose money paid for these ads.'
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build')
with open(os.path.join(ROOT, 'tables', 'windows.tsv'), encoding='utf-8', newline='') as f:
    R = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
D = dt.date.fromisoformat; A, Z = D('2026-01-29'), D('2026-11-05'); ELECTION = D('2026-11-03')
x = lambda d: f'{(d - A).days / (Z - A).days * 100:.3f}%'
w = lambda a, b: f'{((b - a).days + 1) / (Z - A).days * 100:.3f}%'
sixty = {r['sixty_days_before_the_general'] for r in R if r['sixty_days_before_the_general']}; assert len(sixty) == 1; S = D(sixty.pop())
say = lambda d: f'{d:%b} {d.day}'.replace('Mar ', 'March ').replace('Jul ', 'July ').replace('Aug ', 'Aug. ').replace('Sep ', 'Sept. ').replace('Oct ', 'Oct. ').replace('Nov ', 'Nov. ')


def row(r, note=''):
    p = D(r['primary_day'][:10]) if r['primary_day'] else None
    cong = r['on_a_2026_ballot'] == 'seat held'; s = ''
    if cong:
        s += f'<i class="zone" style="left:{x(p - dt.timedelta(30))};width:{w(p - dt.timedelta(30), p)}"></i>'
    a = D(r['tv_first_day'])
    if r['tv_last_day']:
        z = D(r['tv_last_day']); s += f'<i class="{"booked" if r["shown_to_have_run"] == "only ordered" else "run"}" style="left:{x(a)};width:{w(a, z)}"></i>'
    else:
        s += f'<i class="run" style="left:{x(a)};width:{w(a, p)}"></i>'
    if p:
        s += f'<i class="primary{"" if cong else " other"}" style="left:{x(p)}"></i>'
    return f'<div class="name">{html.escape(r["member"])}{f"<small>{note}</small>" if note else ""}</div><div class="track">{s}</div>'


one = sorted((r for r in R if r['on_a_2026_ballot'] == 'seat held' and r['tv_days_from'] == 'station papers'), key=lambda r: (r['primary_day'], r['member'].split()[-1]))
rep = [r for r in R if r['in_an_fec_report'] == 'yes']
out = sorted((r for r in R if r['on_a_2026_ballot'] != 'seat held' and r['tv_first_day']), key=lambda r: r['tv_first_day'] + r['member'])
assert (len(one), len(rep), len(out)) == (13, 1, 3)
months = ''.join(f'<span style="left:{x(dt.date(2026, m, 1))}">{n}</span>' for m, n in ((2, 'Feb.'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'Aug.'), (9, 'Sept.'), (10, 'Oct.')))
body = f'''<div class="kicker">Public First Action’s TV ads, 2026</div>
<h1>TV ads on {len(one)} candidates for Congress fell outside the days when ads must be reported</h1>
<p class="sub">A TV ad that names a candidate for Congress must be reported to the Federal Election Commission in the 30 days before the primary and the 60 days before the election.</p>
<div class="legend"><span><i class="zone"></i>days when ads must be reported</span><span><i class="primary"></i>primary</span><span><i class="run"></i>TV days</span><span><i class="booked"></i>TV days, no bill on file</span></div>
<div class="chart"><div class="last" style="--l:{(S - A).days / (Z - A).days:.5f};--w:{((ELECTION - S).days + 1) / (Z - A).days:.5f}"></div>
<div class="grid">
<div></div><div class="months">{months}</div>
<div class="head first">After the primary, over before the last 60 days (from {say(S)})</div>
{"".join(row(r) for r in one)}
<div class="head">Inside the 30 days, and reported</div>
{"".join(row(r, "from " + say(D(r["tv_first_day"]))) for r in rep)}
<div class="head">Not running for Congress in 2026</div>
{"".join(row(r, "ran for governor" if r["on_a_2026_ballot"] == "another office" else "on no ballot") for r in out)}
</div></div>
<footer><span>TV stations’ public files; Federal Election Commission.</span><span>Days booked on the papers found</span></footer>
<p class="money">{MONEY}</p>'''
CSS = '''*{box-sizing:border-box;margin:0;padding:0}html,body{background:#faf9f5}
body{font-family:Inter,Arial,sans-serif;line-height:1.25;color:#17252d;-webkit-font-smoothing:antialiased;font-synthesis:none}
#card{width:1200px;padding:64px 72px 52px;background:#faf9f5;letter-spacing:-.011em}
.kicker{font-size:21px;font-weight:620;letter-spacing:.09em;text-transform:uppercase;color:#be4426}
h1{font-family:Newsreader,Georgia,serif;font-weight:515;line-height:1.04;letter-spacing:-.035em;font-size:56px;margin-top:20px}
.sub{font-size:24px;line-height:1.35;color:#314049;margin-top:20px}
.legend{display:flex;flex-wrap:wrap;gap:12px 30px;font-size:19px;color:#58656b;margin-top:24px;padding-top:22px;border-top:1px solid #d5d6d0}
.legend span{display:flex;align-items:center;gap:10px}.legend i{position:static!important;transform:none!important;flex:none}
.legend .run,.legend .booked{width:30px;height:16px}.legend .zone{width:22px;height:22px}.legend .primary{width:14px;height:14px;transform:rotate(45deg)!important}
.chart{position:relative;margin-top:20px}
.grid{position:relative;display:grid;grid-template-columns:290px 1fr;row-gap:0}
.last{position:absolute;top:0;bottom:0;left:calc(290px + (100% - 290px)*var(--l));width:calc((100% - 290px)*var(--w));background:#e3dfd2}
.months{position:relative;height:36px;font-size:18px;color:#58656b}.months span{position:absolute;top:4px}
.name{font-size:22px;height:42px;display:flex;align-items:center;gap:10px;white-space:nowrap}.name small{font-size:17px;color:#58656b}
.track{position:relative;height:42px;border-top:1px solid #dcdcd4}
.track i{position:absolute;display:block}
.zone{background:#e3dfd2}.track .zone{top:0;bottom:0}
.run{background:#cf4d2b}.booked{background:#faf9f5;border:2px solid #cf4d2b}.track .run,.track .booked{top:12px;height:18px}
.primary{background:#17252d}.track .primary{width:14px;height:14px;top:14px;margin-left:-5px;transform:rotate(45deg)}.primary.other{background:#8b9499}
.head{grid-column:1/-1;font-size:18px;font-weight:600;color:#58656b;padding:20px 0 6px;position:relative}
.head.first{padding-top:8px}
.money{font-size:19px;line-height:1.4;color:#314049;margin-top:14px}
footer{display:flex;justify-content:space-between;margin-top:30px;padding-top:18px;border-top:1px solid #d5d6d0;font-size:18px;color:#58656b}'''
# the second picture: the candidates for Congress whose ads have a bill or an affidavit on file, and the one ad inside the 60 days
A = D('2026-02-20'); billed = [r for r in one if r['shown_to_have_run'].startswith('yes')]; banks, = [r for r in out if D(r['tv_last_day']) >= S]
assert len(billed) == 12 and banks['member'] == 'Jim Banks' and max(r['tv_last_day'] for r in billed) == '2026-09-01' and S == D('2026-09-04')


def line(r, first=False, other=False):
    p = D(r['primary_day'][:10]) if r['primary_day'] else None; a, z = D(r['tv_first_day']), D(r['tv_last_day'])
    s = f'<i class="run{" else" if other else ""}" style="left:{x(a)};width:{w(a, z)}"></i>' + (f'<i class="primary" style="left:{x(p)}"></i>' if p else '')
    if first:
        s += f'<em style="left:calc({x(p)} + 22px)">primary</em><em style="left:calc({x(z)} + 16px)">on TV</em>'
    return f'<div class="name{" else" if other else ""}">{html.escape(r["member"])}{", on no ballot" if other else ""}</div><div class="track">{s}</div>'


months2 = ''.join(f'<span style="left:{x(dt.date(2026, m, 1))}">{n}</span>' for m, n in ((3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'Aug.'), (9, 'Sept.'), (10, 'Oct.')))
body2 = f'''<h1>The last 60 days began on September 4.<br>The last of these {len(billed)} ads ran on September 1.</h1>
<div class="chart"><div class="last" style="--l:{(S - A).days / (Z - A).days:.5f};--w:{((ELECTION - S).days + 1) / (Z - A).days:.5f}"></div>
<div class="grid">
<div></div><div class="months">{months2}</div>
{"".join(line(r, r is billed[0]) for r in billed)}
{line(banks, other=True)}
</div><div class="last word" style="--l:{(S - A).days / (Z - A).days:.5f};--w:{((ELECTION - S).days + 1) / (Z - A).days:.5f}"><b>ads<br>must be<br>reported</b></div></div>
<p class="money first">TV ads of Public First Action, by the TV stations’ papers found.</p>
<p class="money">{MONEY}</p>'''
CSS2 = '''
#card{padding:60px 64px 48px}h1{font-size:57px;margin-top:0;line-height:1.1}.chart{margin-top:34px}
.grid{grid-template-columns:350px 1fr}.last{left:calc(350px + (100% - 350px)*var(--l));width:calc((100% - 350px)*var(--w));display:flex;justify-content:center;padding-top:200px}
.last.word{background:none}.last b{background:#e3dfd2;height:max-content;padding:2px 6px;font-size:29px;line-height:1.2;font-weight:560;text-align:center;color:#17252d}
.months{height:44px;font-size:23px}.name{font-size:30px;height:66px}.track{height:66px}.track .run{top:18px;height:30px}
.track .primary{width:20px;height:20px;top:23px;margin-left:-8px}.track em{position:absolute;top:18px;font-style:normal;font-size:24px;color:#58656b}
.track .run.else{background:#5b7a8c}.name.else{color:#3f6074}.money{font-size:21px}.money.first{margin-top:30px;border-top:1px solid #d5d6d0;padding-top:20px}'''
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'twelve.html'), 'w', encoding='utf-8').write(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>The last 60 days and the TV ads</title><style>\n{CSS}{CSS2}\n</style></head><body><div id="card">\n{body2}\n</div></body></html>\n')
open(os.path.join(OUT, 'calendar.html'), 'w', encoding='utf-8').write(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>The days of the TV ads</title><style>\n{CSS}\n</style></head><body><div id="card">\n{body}\n</div></body></html>\n')
print('calendar.html made:', len(one), 'candidates for Congress,', len(rep), 'reported,', len(out), 'not running for Congress')
