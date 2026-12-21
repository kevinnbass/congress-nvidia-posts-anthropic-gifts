"""Rebuild the picture, its labels, and the accessible page.

Run python3 -IB build/draw.py --check in the figure folder.
Use --outdir NEW to write copies of the generated files to a new directory.
"""
from __future__ import annotations
import argparse
import csv
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from functools import lru_cache
from hashlib import sha256
import io
from html import escape as esc
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'record'
FONTS = ROOT / 'build' / 'fonts'
STYLE = {
    'paper': '#faf9f5', 'ink': '#141413', 'body': '#4a4843',
    'muted': '#77736a', 'rule': '#e1dcd0', 'accent': '#c96442',
    'rust': '#9a3e20',
    # family, pixels, weight, optical size
    'kicker': ('inter', 74, 620, 18),
    'heading': ('newsreader', 162, 650, 50),
    'intro': ('inter', 98, 450, 20),
    'period': ('inter', 84, 590, 20),
    'finding': ('inter', 106, 690, 20),
    'key': ('inter', 89, 500, 20),
    'group': ('inter', 122, 640, 20),
    'total': ('newsreader', 183, 650, 50),
    'amount': ('inter', 96, 620, 20),
    'pac': ('inter', 86, 500, 20),
    'pac_number': ('inter', 103, 690, 20),
    'action': ('inter', 80, 620, 20),
    'source': ('inter', 74, 460, 18)
}
W, H, L, R = 3000, 3000, 135, 2865
BILL = 'S.6088'
FIRST = '2025-01-01'
LAST = '2026-06-30'
COMPANIES = ('anthropic','amazon','amd','apple','dell','google','intel',
             'meta','micron','microsoft','nvidia','openai','oracle','qualcomm')
SIDES = ('anthropic', 'others')
def require(ok, why):
    if not ok:
        raise ValueError(why)

def money(v):
    return f'${v.quantize(D(1), rounding=ROUND_HALF_UP):,}'

def calendar(iso):
    d = date.fromisoformat(iso)
    month = {1:'Jan.',6:'June',12:'Dec.'}[d.month]
    return f'{month} {d.day}, {d.year}'

def table_bytes(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=list(rows[0]), delimiter='\t',lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode()


def read_table(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def load():
    return dict(roster=read_table(SOURCE/'bill/CARD_ROSTER.tsv'),
                totals=read_table(SOURCE/'money/JUNE_MEMBER.tsv'),
                chart=read_table(SOURCE/'money/chart.tsv'))

def compute(roster,totals,chart):
    senators = [r for r in roster if r['document']==BILL]
    keys = [r['member_key'] for r in senators]
    require(len(set(keys))==len(senators)==8 and all(r['chamber']=='Senate' for r in senators),'Senate roster')
    sponsors = [r for r in senators if r['role']=='sponsor']
    co = [r for r in senators if r['role']=='original cosponsor']
    require(len(co)==7 and len(sponsors)==1 and sponsors[0]['member_key']=='cotton','introduction')
    day=sponsors[0]['calendar_date']
    require(day=='2026-12-20' and all(r['calendar_date']==day for r in senators),'calendar day')
    by_key={r['member_keys']:r for r in totals}
    require(len(roster)==12 and len(by_key)==len(totals)==14,'two groups and twelve members')
    bill=by_key[' '.join(keys)]
    letter=[r for r in roster if r['document']!=BILL]
    require(len(letter)==4 and all('direct addressee' in r['role'] for r in letter),'letter group')
    four=by_key[' '.join(r['member_key'] for r in letter)]
    require(all((r['start'],r['end'])==(FIRST,LAST) for r in totals),'period')
    fields={'direct':'direct_after_reattribution','allocated_to_own':'own_jfc_before_expenses',
            'net_recorded':'employer_total','campaign':'own_campaign','leadership_PAC':'own_leadership',
            'direct_gross':'pac_gross','refund_usd':'pac_refund','own_net_including_allocations':'pac_net'}
    sides={'anthropic':'anthropic','others':'other_13'}
    amounts={}
    for r in chart:
        who,field=r['group'],r['field']
        require(who in sides and (who,field) not in amounts and (r['start'],r['end'])==(FIRST,LAST),'unique chart cell')
        require(r['recipients'].split()==keys,'chart recipients')
        expect=COMPANIES[:1] if who=='anthropic' else COMPANIES[1:]
        require(sorted(r['firms'].split())==sorted(expect),'employer set')
        v=D(r['usd'])
        require(money(v)==r['rounded'],'rounding')
        if field in fields:
            require(v==D(bill[sides[who]+'_'+fields[field]]),'amount for '+who+' '+field)
        else:
            require(field in ('adjustment','allocation_by_transfer') and v==0,'other chart cells')
        amounts[who,field]=v
    require(len(amounts)==20,'chart coverage')
    for row in totals:
        for prefix in sides.values():
            def amount(col):
                return D(row[prefix+'_'+col])
            require(amount('direct_after_reattribution')+amount('own_jfc_before_expenses')==
                    amount('employer_total')==amount('own_campaign')+amount('own_leadership'),'personal sum')
            require(amount('pac_gross')-amount('pac_refund')==amount('pac_net'),'PAC net')
    require(amounts['anthropic','net_recorded']>amounts['others','net_recorded'] and
            amounts['anthropic','direct']<amounts['others','direct'],'headline and reversal')
    require(amounts['anthropic','own_net_including_allocations']==0 and
            amounts['others','own_net_including_allocations']>0,'PAC contrast')
    return dict(period=f'{calendar(FIRST)} – {calendar(LAST)}',day=calendar(day),sponsor=sponsors[0]['member_name'],
                members=senators,cosponsors=len(co),others=len(COMPANIES)-1,amt=amounts,by_key=by_key,
                letter=letter,bill=bill,four=four)

@lru_cache(None)
def font(name):
    family, size, weight, optical = STYLE[name]
    f = ImageFont.truetype(str(FONTS/(family+'.woff2')),size)
    f.set_variation_by_axes([weight,optical] if family=='newsreader' else [optical,weight])
    return f

def scene(c):
    im = Image.new('RGB',(W,H),STYLE['paper'])
    draw = ImageDraw.Draw(im)
    elements, marks = [], []
    def rect(name, x, y, x1, y1, color, value=''):
        require(L<=x<x1<=R and 0<y<y1<H, 'rectangle bounds '+name)
        draw.rectangle((x,y,x1-1,y1-1), fill=STYLE[color])
        marks.append(dict(id=name,left=x,top=y,right=x1,bottom=y1,color=STYLE[color],usd=value))
    def rule(y):
        rect(f'rule_{y}',L,y,R,y+4,'rule')
    def put(name, s, x, top, style, color='ink', align='left', tracking=0):
        f = font(style)
        family, size, weight, optical = STYLE[style]
        opts = dict(font=f, anchor='ls', features=['tnum'] if family=='inter' else None)
        runs = list(s) if tracking else [s]
        positions = []
        advance = 0.0
        for run in runs:
            positions.append(round(advance))
            advance += f.getlength(run,features=opts['features']) + tracking
        boxes = [draw.textbbox((px,0),run,**opts) for px,run in zip(positions,runs)]
        x0,y0,x1,y1 = [fn(b[i] for b in boxes) for i,fn in enumerate((min,min,max,max))]
        dx = round(x-{'left':x0, 'center':(x0+x1)/2,'right':x1}[align])
        dy = top - y0
        require(L<=dx+x0<dx+x1<=R and 0<top<dy+y1<H, f'overflow {name} {dx+x0} {dx+x1}')
        for px,run in zip(positions,runs):
            draw.text((dx+px,dy),run,fill=STYLE[color],**opts)
        elements.append(dict(id=name,text=s,left=dx+x0,top=top,right=dx+x1,bottom=dy+y1,
                             baseline=dy,font=family,size=size,weight=weight,optical=optical,tracking=tracking,color=STYLE[color]))
        return dx+x1
    n = c['others']
    values = c['amt']
    put('kicker',f'CHIP EXPORT BILL   /   {BILL}',L,83,'kicker','muted',tracking=7)
    put('chamber','U.S. SENATE',R,86,'kicker','muted','right',7)
    rule(190)
    put('head_1','Gifts listing Anthropic topped those',L,257,'heading')
    put('head_2',f'listing {n} other tech firms combined',L,433,'heading')
    put('intro_1',f'Campaign and leadership PAC filings for Sen. {c["sponsor"]}',L,673,'intro','body')
    put('intro_2',f'and the bill’s {c["cosponsors"]} original cosponsors.',L,796,'intro','body')
    put('gifts','Itemized gifts',L,961,'period','body')
    put('period',c['period'],R,963,'period','body','right')
    put('scope','Latest employer field   ·   Selected firms and subsidiaries',L,1085,'period','body')
    rule(1230)
    put('reversal','Without joint fundraising, the other firms led.',L,1290,'finding')
    rect('direct_key',L,1450,L+63,1513,'ink')
    put('direct_key','Direct gifts',L+94,1446,'key')
    rect('joint_key',873,1450,936,1513,'accent')
    put('joint_key','Joint fundraising allocations before costs',967,1446,'key')
    scale = D(R-L)/values['anthropic','net_recorded']
    for side,label,y in [('anthropic','Anthropic',1595),('others',f'{n} other firms combined',2017)]:
        total,direct,joint = [values[side,k] for k in ('net_recorded','direct','allocated_to_own')]
        j = L+round(direct*scale)
        end = L+round(total*scale)
        put(side+'_label',label,L,y+42,'group')
        put(side+'_total',money(total),R,y,'total','ink','right')
        yb = y+203
        rect(side+'_direct',L,yb,j,yb+61,'ink',direct)
        rect(side+'_joint',j,yb,end,yb+61,'accent',joint)
        put(side+'_direct',money(direct),(L+j)/2,yb+89,'amount','ink','center')
        put(side+'_joint',money(joint),(j+end)/2,yb+89,'amount','rust','center')
    rule(2450)
    put('pac_label','Net receipts from identified',L,2483,'pac','body')
    put('pac_label_2','company PACs',L,2585,'pac','body')
    put('pac_a','Anthropic',2050,2483,'pac','body','right')
    put('pac_a_value',money(values['anthropic','own_net_including_allocations']),2050,2576,'pac_number','ink','right')
    put('pac_b','Others',R,2483,'pac','body','right')
    put('pac_b_value',money(values['others','own_net_including_allocations']),R,2576,'pac_number','ink','right')
    rule(2715)
    put('passage',f'The Senate passed {BILL} by unanimous consent on {c["day"]}.',L,2761,'action')
    put('sources','FEC filings   ·   Senate floor log   ·   Congressional Record',L,2869,'source','muted')
    return im,elements,marks

def inspect_scene(elements, marks):
    layers = elements + marks
    for i, a in enumerate(layers):
        require(a.get('size',70)>=70,'type too small')
        for b in layers[:i]:
            dx = min(a['right'], b['right'])-max(a['left'], b['left'])
            dy = min(a['bottom'], b['bottom'])-max(a['top'], b['top'])
            require(dx<=0 or dy<=0, f'overlap {a["id"]} {b["id"]}')


def dollar(n):
    v=D(n)
    return f'\u0024{v:,.2f}' if v!=int(v) else f'\u0024{int(v):,}'

def page(c,alt):
    def table(title,head,items,summary):
        def line(row,name,tag='tr'):
            return ('<'+tag+'><th scope="row">'+esc(name)+'</th>'+
                    ''.join('<td>'+dollar(row[h])+'</td>' for h in head)+'</'+tag+'>')
        return ('<table><caption>'+esc(title)+'</caption><thead><tr><th scope="col">Committee group</th>'+
                ''.join('<th scope="col">'+esc(v)+'</th>' for v in head.values())+'</tr></thead><tbody>'+
                ''.join(line(c['by_key'][x['member_key']],x['member_name']) for x in items)+'</tbody><tfoot>'+
                line(summary,'Total')+'</tfoot></table>')
    def pair(cols):
        return (table('Sponsor and original cosponsors',cols,c['members'],c['bill'])+
                table('Direct addressees of the letter',cols,c['letter'],c['four']))
    def compare(title,measures):
        s='<table><caption>'+esc(title)+'</caption><thead><tr><th scope="col">Source</th><th scope="col">Anthropic</th><th scope="col">Other firms</th></tr></thead><tbody>'
        for label,key in measures:
            s+='<tr><th scope="row">'+esc(label)+'</th>'+''.join('<td>'+dollar(c['bill'][who+'_'+key])+'</td>' for who in ('anthropic','other_13'))+'</tr>'
        return s+'</tbody></table>'
    personal={'anthropic_employer_total':'Anthropic','other_13_employer_total':'Other 13'}
    pacs={'anthropic_pac_net':'AnthroPAC','other_13_pac_net':'Other PACs'}
    breakdown=compare('Eight senators · itemized personal gifts',[
        ('Direct','direct_after_reattribution'),('Joint shares','own_jfc_before_expenses'),('Total','employer_total')])
    bypac=compare('Eight senators · company PACs',[
        ('Receipts','pac_gross'),('Refunds','pac_refund'),('Net','pac_net')])
    html="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The eight senators on the chip export bill | S.6088</title>
<style>
@font-face{font-family:Inter;src:url(build/fonts/inter.woff2) format("woff2");font-display:swap}
@font-face{font-family:Newsreader;src:url(build/fonts/newsreader.woff2) format("woff2");font-display:swap}
*{box-sizing:border-box}
body{margin:0;background:#faf9f5;color:#201f1c;font:1rem/1.6 Inter,system-ui,sans-serif}
main{max-width:920px;margin:auto;padding:clamp(14px,3vw,34px)}
h1,h2{font-family:Newsreader,Georgia,serif;font-weight:590;line-height:1.08;margin:.5em 0 .35em}
h1{font-size:clamp(2rem,5vw,3.3rem)}h2{font-size:clamp(1.6rem,3vw,2.1rem)}
p{max-width:74ch;margin:.65em 0}strong{font-weight:640}
a{color:#873919;text-underline-offset:3px}a:focus-visible{outline:3px solid #873919}
header{border-top:4px solid #28251f;padding:1.1rem 0}
header div{font-size:.78rem;font-weight:650;letter-spacing:.11em;text-transform:uppercase}
nav{display:flex;gap:7px 1.3rem;flex-wrap:wrap;font-size:.9rem;padding:.7rem 0}
figure{margin:.5rem 0}img{width:100%;height:auto;display:block;border:1px solid #e2dacc}
section{border-top:1px solid #cbc5b9;padding:1rem 0;margin-top:1.2rem}
table{border-collapse:collapse;font-size:clamp(.83rem,2vw,1rem);width:100%;margin:1.25rem 0 1.9rem;font-variant-numeric:tabular-nums}
td,th{padding:.53rem .6rem;border-bottom:1px solid #ddd8ce;text-align:right}
th:first-child{text-align:left}td{white-space:nowrap}tbody th{font-weight:430}
caption{font-weight:645;text-align:left;padding:0 0 .45em;color:#863d23}
thead{color:#49463e;font-size:.91em}tfoot{font-weight:655;border-top:2px solid #58554e}
tbody tr:hover{background:#eeeae0}
@media(max-width:500px){td,th{padding:.5em .25em}header div{font-size:.72rem}nav{column-gap:.85rem}table{font-size:clamp(.73rem,3.42vw,.91rem)}}
@media print{nav{display:none}figure,table{break-inside:avoid}img{max-height:78vh;object-fit:contain}}
</style>
<main>
<header><div>S.6088 &nbsp;·&nbsp; U.S. Senate</div>
<h1>The eight senators on the chip export bill</h1>
<p>Gifts listing Anthropic as the employer exceeded those listing thirteen other tech firms combined. Without shares from joint fundraisers, the other firms led. The comparison uses the employer fields on gifts itemized by campaigns and leadership PACs from January 1, 2025 through June 30, 2026.</p>
<nav aria-label="On this page"><a href="#gifts">Personal gifts</a><a href="#pacs">Company PACs</a><a href="#bill">Bill and letter</a><a href="#records">Records</a></nav></header>
<figure><a href="figure.png"><img width="3000" height="3000" src="figure.png" alt="ALT_HERE"></a></figure>
<section id="gifts"><h2>How the split changes the result</h2>
<p>A committee can report a donor’s share of a transfer from a joint fundraiser. The orange segments show those shares before expenses. Counting the full gift again would include money for other recipients.</p>
BREAKDOWN_HERE
<p><strong>One gift, three recipients.</strong> The Pete Ricketts Victory Fund listed a $17,000 gift from Jacob Ehrlich. The campaign listed $3,500 and American Excellence PAC listed $5,000. The National Republican Senatorial Committee listed the other $8,500. Only the first two shares count for Ricketts.</p>
<p>These are employer labels as filed, including selected subsidiaries. The comparison group consists of AMD, Amazon, Apple, Dell, Google, Intel, Meta, Micron, Microsoft, Nvidia, OpenAI, Oracle and Qualcomm. Seven amended Ricketts lines now say OpenAI. The other firms still lead on direct gifts if all seven are omitted.</p>
PERSONAL_HERE
</section><section id="pacs"><h2>Company PACs</h2>
<p>The campaign and leadership committees also listed receipts from company PACs. These amounts use recipient dates and subtract reported refunds. Apple and OpenAI lack a matching PAC here. Nvidia’s PAC began reporting later.</p>
BYPAC_HERE
<p>In the group of four, Mike Rogers’s committees listed $6,500 in receipts dated June 23. AnthroPAC listed payments dated July 7. A later round of receipts and refunds offsets. The records leave open which payments were returned.</p>
PACS_HERE
</section><section id="bill"><h2>Two groups of lawmakers</h2>
<p>Tom Cotton introduced S.6088 with seven original cosponsors. The Senate passed the bill by unanimous consent on December 20, 2026, during the legislative day of December 19. There was no roll call on passage.</p>
<p>On September 3, five trade associations wrote to the four Armed Services leaders about three earlier defense bill amendments. Their letter opposed including the proposals. In November, Dario Amodei urged Congress to include them and linked three House bills. The two requests preceded S.6088.</p>
<p><a href="record/bill/letter.tsv">The address blocks</a> distinguish the four recipients from nine people copied on the letter. See the <a href="record/bill/statements.tsv">two requests</a> and the <a href="record/bill/proposals.tsv">links to the bills</a>.</p>
<p>Committee filings establish neither a personal payment to a member nor a reason for legislative action.</p></section>
<section id="records"><h2>Read the records</h2>
<p>Money in this comparison stops in June. The filing archive includes later amendments through December 9. The <a href="record/money/sensitivity.tsv">additional comparisons</a> show what changes under other counting rules. The picture rounds to dollars. These tables retain cents where needed.</p>
<nav aria-label="Files"><a href="record/money/JUNE_MEMBER.tsv">Member totals</a><a href="record/money/JUNE_COMPANY.tsv">Company detail</a><a href="record/bill/CARD_ROSTER.tsv">Names and roles</a><a href="claims.tsv">Claims</a><a href="sources.tsv">Sources</a><a href="LIMITS.md">Limits</a><a href="REPRODUCE.md">Reproduction</a></nav>
</section></main></html>
"""
    for key,value in [('ALT',esc(alt.strip(),quote=True)),('BREAKDOWN',breakdown),('BYPAC',bypac),('PERSONAL',pair(personal)),('PACS',pair(pacs))]:
        html=html.replace(key+'_HERE',value)
    return html.encode('utf-8')
def products():
    c=compute(**load())
    im, elements, marks = scene(c)
    inspect_scene(elements, marks)
    v = c['amt']
    a, b = ({field: money(x) for (who,field),x in v.items() if who==side} for side in SIDES)
    co = ', '.join(r['member_name'] for r in c['members'] if r['role']=='original cosponsor')
    alt = (
        f'The Senate passed chip export bill {BILL} by unanimous consent on {c["day"]}. '
        f'Two bars compare itemized gifts from {c["period"]} in campaign and leadership PAC filings '
        f'for sponsor {c["sponsor"]} and the {c["cosponsors"]} original cosponsors ({co}). '
        'The comparison uses the latest employer field for selected firms and subsidiaries. '
        f'Gifts listing Anthropic totaled {a["net_recorded"]}, including {a["direct"]} in direct gifts '
        f'and {a["allocated_to_own"]} in joint fundraising allocations before costs. '
        f'Gifts listing {c["others"]} other tech firms combined totaled {b["net_recorded"]}, '
        f'with {b["direct"]} in direct gifts and {b["allocated_to_own"]} in allocations before costs. '
        'The other firms led on direct gifts alone. '
        f'Separately, net receipts from identified company PACs were {a["own_net_including_allocations"]} '
        f'for Anthropic and {b["own_net_including_allocations"]} for the others. '
        'Sources include FEC filings, the Senate floor log and the Congressional Record.\n')

    buf=io.BytesIO()
    im.save(buf,format='PNG')
    for mark in marks:
        if mark['usd']=='':
            mark['usd']='NA'
    for element in elements+marks:
        element['source']='figure.png'
        element['sha256']=sha256(buf.getvalue()).hexdigest()
    return {'figure.png':buf.getvalue(),'figure.html':page(c,alt),'ALT.txt':alt.encode(),
            'record/art/bounds.tsv':table_bytes(elements),'record/art/marks.tsv':table_bytes(marks)}

def control():
    data=load()
    base=compute(**data)
    png=products()['figure.png']
    require(sha256(png).hexdigest()=='a5d00e1f62a56a784263b507f618a372c5107eddd802a267ce5987c0f0df6dc6','original picture')
    sample=next(r for r in data['chart'] if r['group']=='anthropic' and r['field']=='direct')
    sample['usd']=str(D(sample['usd'])+1)
    sample['rounded']=money(D(sample['usd']))
    try:
        compute(**data)
    except ValueError as ex:
        require(str(ex)=='amount for anthropic direct','unexpected control result')
    else:
        raise ValueError('missed a change to a printed amount')
    attempted=load()
    attempted['roster'][0]['role']='original cosponsor'
    try:
        compute(**attempted)
    except ValueError as ex:
        require(str(ex)=='introduction','unexpected roster control result')
    else:
        raise ValueError('missed a change to the sponsor')
    test=base['amt']['anthropic','direct']
    base['amt']['anthropic','direct']=test+1000
    im,_,_=scene(base)
    buf=io.BytesIO()
    im.save(buf,format='PNG')
    require(buf.getvalue()!=png,'renderer did not respond to a change in the direct bar')
    print('PASS controls on amount, sponsor and rendering')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check',action='store_true')
    action.add_argument('--outdir',type=Path)
    action.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:
        return control()
    files=products()
    require(len(files)==5,'file count')
    if args.check:
        for name,b in files.items():
            require((ROOT/name).read_bytes()==b,name+' differs')
    else:
        args.outdir.mkdir(parents=True,exist_ok=False)
        for name,b in files.items():
            q=args.outdir/name
            q.parent.mkdir(parents=True,exist_ok=True)
            with q.open('xb') as f:
                f.write(b)
            require(q.read_bytes()==b,'write '+name)
    print('PASS',len(files),'files',sha256(files['figure.png']).hexdigest())

if __name__=='__main__':
    main()
