"""Recount, check every data mark and label, replay the files, and exercise the controls."""
import argparse
import base64
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from html import unescape
from itertools import combinations
import math
from pathlib import Path
import re
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import ImageColor
from art import ACCENT, BODY, FAINT_DOT, FONTS, H, INK, LEFT, MUTED, PAPER, RIGHT, W, Card
from data import ROOT, ROWS, RANKS, CELLS, RULES, check, load, table, tsv
from render import SHARE_ORDER, build, g0, g1, g2, g3

FIGURES = ('g0','g1','g2','g3')
FONTS_SHA = {
    'inter.woff2':'98b7ea567461651c00ba2b7f69a4e5d81f1dc64256b26e87cd2d8900eded670e',
    'newsreader.woff2':'6e99f8355a8f455c267fef573ffa999f7179ec95f37a7ec0e0d640a025aa0078',
    'inter-license.txt':'5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57',
    'newsreader-license.txt':'fdfad38143ec470553cae82a1e45320bdd1b9ec70415d37bd0171051d8a4ded8'
}


def expect_fault(label, detail, method):
    try:
        method()
    except ValueError as exc:
        check(detail in str(exc), f'{label} wrong rejection: {exc}')
        print('REJECTED', label, '-', exc)
        return
    raise AssertionError('accepted fault: '+label)


def filing_method(text, location):
    check(all(wording in text for wording in
              ('employer or occupation field', 'spelling variants', 'FEC filings')),
          'employee matching method in '+location)


def recipient_rows(study):
    # Build this order independently of the renderer, without rounding or reading the gap rank.
    rows=sorted(study.companies,key=lambda c:Fraction(-c.own.hits,c.own.size))
    check([co.key for co in rows]==('anthropic google microsoft meta qualcomm amazon jpmorgan_chase '
          'comcast goldman_sachs att broadcom intel lockheed_martin boeing walmart pfizer').split(),
          'G0 recipient share order')
    check([co.key for co in rows if 2*co.own.hits>=co.own.size]==['anthropic'],'G0 half comparison')
    return rows


def check_share_table(rows):
    source=table(ROOT/ROWS)
    cards=[r for r in source if r['shown_as']=='ranked']
    cards.sort(key=lambda r:Fraction(-int(r['with_1000_or_more']),int(r['pac_recipients'])))
    check(len(rows)==len(cards)==16,'G0 share table size')
    copied='company pac_recipients with_1000_or_more share_own_pac_recipients other_members with_1000_or_more_others share_other_members'.split()
    for i,(r,src) in enumerate(zip(rows,cards),1):
        check(r=={'share_rank':str(i),**{k:src[k] for k in copied},'gap_rank':src['place']},
              f'G0 share table row {i}')
    check({r['company'] for r in source if r['shown_as']!='ranked' and r['mark'].startswith('cannot move:')}==
          {'amd','micron','nvidia'},'G0 original exclusions')
    check({r['company'] for r in cards if '+' in r['pac_ids']}=={'att','jpmorgan_chase'},'G0 combined funds')


def sources(study):
    series={r['source_id']:r for r in table(ROOT/'sources.tsv') if r['source_id'].startswith('G-REPO-EMPLOYEE-LINES-')}
    check(set(series)=={f'G-REPO-EMPLOYEE-LINES-{i:02d}' for i in range(1,5)},'employee source set')
    for key, row in series.items():
        filing_method(row['what'],key)
        check('reversed fields' in row['what'],'reversed fields in '+key)
    # Cross-check the three threshold changes in the corrected input and every rank.
    for f,h in FONTS_SHA.items():
        check(sha256((FONTS/f).read_bytes()).hexdigest()==h, 'font drift '+f)
    by = {c.key:c for c in study.companies}
    check(by['google'].own.hits==108 and by['att'].own.hits==56 and
          by['lockheed_martin'].own.hits==43, 'SD6 adjustment')
    check(by['google'].signed=='+16', 'round directly from the counts')
    check([c.key for c in study.companies if c.gap<0] == ['pfizer','walmart'], 'negative companies')
    check(sum(c.gap>0 for c in study.companies)==14,'positive companies')
    peers = study.companies[1:]
    check(sum(c.gap>study.middle.gap for c in peers)==sum(c.gap<study.middle.gap for c in peers)==7,
          'middle of 15 by difference')
    ratio_order = sorted(study.companies,key=lambda c:c.own.share/c.other.share,reverse=True)
    check([c.key for c in ratio_order[:3]]==['qualcomm','broadcom','anthropic'],'ratio guard')
    check(len(recipient_rows(study))==16,'G0 eligible group')
    print('PASS  Corrected full-period counts and 16 ranks. Amazon eighth of 15 peers. Negative Pfizer and Walmart.')


def segment_intersects(box, line):
    # Slab test for a stroke against a text rectangle, including half the stroke width.
    x,y,x1,y1,w=line
    lo,hi=0,1
    for d,start,end in ((0,x,x1),(1,y,y1)):
        a,b=box[d]-w/2,box[d+2]+w/2
        if start==end:
            if not a<=start<=b:
                return False
        else:
            u,v=(a-start)/(end-start),(b-start)/(end-start)
            lo,hi=max(lo,min(u,v)),min(hi,max(u,v))
            if lo>hi:
                return False
    return True


def layout(card):
    check(min(card.sizes.values())*390/W>=9, 'type under 9 px at 390')
    for key,(x,y,a,b) in card.boxes.items():
        check(LEFT-1<=x<a<=RIGHT+1 and 10<y<b<H-10,'text outside margin '+key)
        for mark,(_,v) in card.marks.items():
            if len(v)==3:
                mx,my,r=v
                dx,dy=max(x-mx,0,mx-a),max(y-my,0,my-b)
                hit=dx*dx+dy*dy<=r*r
            else:
                hit=segment_intersects((x,y,a,b),v)
            check(not hit,'text over mark '+key+' / '+mark)
    for (k,a),(l,b) in combinations(card.boxes.items(),2):
        check(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1],'text collision '+k+' / '+l)
    for k,(_,v) in card.marks.items():
        if len(v)==3:
            x,y,r=v
            check(LEFT<=x-r and x+r<=RIGHT and r<y<H-r, 'dot outside '+k)
        else:
            check(all(LEFT<=x<=RIGHT for x in v[:4:2]) and all(1<y<H for y in v[1:4:2]),
                  'line outside '+k)


def labels(card,s):
    text={r[1]:r[3] for r in card.elements if r[2]=='text'}
    a=s.first
    check(text['foot.1'].startswith('The study counts '+str(a.own.size)+' AnthroPAC recipients'),
          'study count label')
    check(text['foot.2']=='The overlap alone cannot show coordination.', 'overlap limit')
    check(f'{s.roster} members on Nov. 26, 2026' in text['foot.3'] and 'joint fundraisers' in text['foot.3'],
          'roster or committee coverage')
    check('Jan. 1, 2025' in text['foot.4'] and 'Nov. 23' in text['foot.4'] and
          'through Dec. 3, 2026' in text['foot.4'], 'file coverage dates')
    all_text=' '.join(text.values())
    check(s.money in all_text and 'in total' in all_text or s.money in all_text and 'a total of' in all_text,
          'employee threshold')
    check(not any(x in all_text for x in ('record/','.tsv',' times ','point gap')), 'visible metadata or multiple')
    check(len(card.keys)==len(card.elements)==len(card.boxes)+len(card.marks),'element coverage')
    for r in card.elements:
        check(r[5].split()[0] in (ROWS,RANKS,RULES) and r[6].startswith('G-'), 'source reference '+r[1])
    if card.ident=='g0':
        check(text['title.1'].startswith(a.own.count+' AnthroPAC recipients') and
              text['title.2']==f'at least {s.money} from Anthropic employees.', 'G0 headline')
        check(text['comparison']==f'None of the other {len(s.companies)-1} ranked companies reached half.',
              'G0 comparison scope')
        check('linked committees' in text['guide'] and text['key.own']=='Members its PAC gave to' and
              text['key.other']=='Other members' and text['column.own']=='PAC recipients', 'G0 legend')
        for tick in (0,50,100):
            check(text[f'axis.{tick}']==f'{tick}%','G0 axis units')
        for co in recipient_rows(s):
            k=co.key+'.'
            check(text[k+'company']==co.name and text[k+'count']==co.own.count and
                  text[k+'percent']==co.own.percent,'G0 row '+co.key)
    elif card.ident=='g1':
        check(text['title.1'].startswith(a.own.count), 'G1 headline count')
        check(text['b.name']==s.middle.name and 'other 15 companies by gap' in text['b.selection'],'Amazon label')
        for co in [a,s.middle]:
            for side in ('own','other'):
                k=co.key+'.'+side
                g=getattr(co,side)
                check(text[k+'.count']==g.count and text[k+'.percent']==g.percent,'G1 count '+k)
                check(text[k+'.label']==('Members its PAC gave to' if side=='own' else 'Other members'),
                      'G1 group label '+k)
    elif card.ident=='g2':
        check(text['a.gap']==a.signed and text['a.name']==a.name,'G2 lead gap')
        check(text['a.group.0.label']=='PAC recipients' and text['a.group.1.label']=='Other members',
              'G2 group label')
        for i,g in enumerate((a.own,a.other)):
            check(text[f'a.group.{i}.share']==f'{g.count}  ({g.percent})', 'G2 counts')
        for co in s.companies[1:]:
            check(text[co.key+'.gap']==co.signed and text[co.key+'.company']==co.name,
                  'G2 printed gap '+co.key)
        for v in range(0,51,10):
            check(text['tick.'+str(v)]==(f'+{v}' if v else '0'),'G2 tick')
    else:
        check(text['left.group']=='Other members' and text['right.group']=='Members its PAC gave to',
              'G3 group label')
        for key,g in (('oth',a.other),('own',a.own)):
            check(text[f'a.{key}.percent']==g.percent and text[f'a.{key}.count']==g.count,'G3 bases '+key)
        for v in range(0,101,25):
            check(text['gridlabel.'+str(v)]==f'{v}%','G3 scale')


def bars(card,s,img,elements,kinds):
    rows=recipient_rows(s)
    check(all(kinds[k]==len(rows) for k in ('bar','tick','track','separator')), 'G0 mark count')
    def center(box,axis):
        return sum(box[axis::2])/2
    ordered=sorted(rows,key=lambda c:card.marks[c.key+'.bar'][1][1])
    check(ordered==rows,'G0 printed order')
    left,_,right,_,_=card.marks[rows[0].key+'.track'][1]
    check(right>left,'G0 axis direction')
    span=right-left
    for tick in (0,50,100):
        check(abs(center(card.boxes[f'axis.{tick}'],0)-left-span*tick/100)<.6,'G0 axis position')
    mid,top,mid2,bottom,_=card.marks['axis.half'][1]
    check(mid==mid2==left+span/2,'G0 half axis')
    previous=None
    for co in rows:
        k=co.key+'.'
        x,y,x1,y1,height=card.marks[k+'bar'][1]
        other,lo,other2,hi,width=card.marks[k+'tick'][1]
        check(card.marks[k+'track'][1][:4]==(left,y,right,y) and top<y<bottom,'G0 shared scale '+co.key)
        check(x==left and y==y1 and abs(x1-x-span*co.own.hits/co.own.size)<.001,'G0 exact bar '+co.key)
        check(other==other2 and abs(other-left-span*co.other.hits/co.other.size)<.001 and lo<y<=hi,
              'G0 exact tick '+co.key)
        check((other>x1)==(co.key in ('pfizer','walmart')),'G0 tick direction '+co.key)
        sep=card.marks[k+'separator'][1]
        check(sep[:4]==(other,lo,other2,hi) and sep[4]>width and hi-lo>height and
              hi+6<y+height/2 and (previous is None or lo>previous),'G0 marker clearance '+co.key)
        previous=y+height/2
        for field in ('company','count','percent'):
            check(abs(center(card.boxes[k+field],1)-y)<.6 and elements[k+field][5].startswith(co.ref),
                  'G0 aligned label '+k+field)
        for mark,side in [('bar','own'),('tick','other')]:
            group=getattr(co,side)
            row=elements[k+mark]
            check(row[4]==f'{group.count} ({100*group.hits/group.size:.6f}%)' and
                  row[5]==co.ref+' '+side,'G0 ledger '+k+mark)
        # Probe each bar before its tick and each tick at its center, away from the white separator.
        for mark,px,hue in [('bar',(left+min(x1,other))/2,ACCENT if co==s.first else BODY),
                            ('tick',other,INK)]:
            pixel=img.getpixel((round(px),round(y)))
            check(card.colors[k+mark]==hue and max(abs(a-b) for a,b in zip(pixel,ImageColor.getrgb(hue)))<=3,
                  'G0 rendered color '+k+mark)
        # The tick is allowed over the upper part of the bar. Its end must remain clear below.
        bar_y=round((hi+y+height/2)/2)
        for px,hue in [(x1-3,card.colors[k+'bar']),(x1+3,PAPER)]:
            pixel=img.getpixel((round(px),bar_y))
            check(max(abs(a-b) for a,b in zip(pixel,ImageColor.getrgb(hue)))<=5,
                  'G0 bar endpoint '+co.key)


def marks(card,s,img):
    kinds=Counter(t for t,_ in card.marks.values())
    points={k:v for k,(t,v) in card.marks.items() if t=='dot'}
    elements={r[1]:r for r in card.elements}
    if card.ident=='g0':
        bars(card,s,img,elements,kinds)
    elif card.ident=='g1':
        check(kinds['dot']==s.roster*2 and kinds['legend']==2, 'G1 denominator')
        for co in [s.first,s.middle]:
            for side in ('own','other'):
                g=getattr(co,side)
                coords=[]
                for i in range(1,g.size+1):
                    key=f'{co.key}.{side}.{i:03d}'
                    check(key in points, 'missing ordinal '+key)
                    check(card.colors[key]==(ACCENT if i<=g.hits else FAINT_DOT), 'G1 color '+key)
                    check(elements[key][5]==f'{co.ref} {side} ordinal={i}', 'G1 source ordinal')
                    coords.append(points[key])
                check(len(set(coords))==g.size, 'repeated ordinal coordinates')
        check(len({r for x,y,r in points.values()})==1, 'unequal member dots')
    elif card.ident=='g2':
        check(kinds['dot']==len(s.companies), 'G2 company count')
        zero=card.marks['axis.zero.1'][1][1]
        y50=sum(card.boxes['tick.50'][1::2])/2
        scale=(zero-y50)/50
        check(scale>0,'G2 inverted scale')
        for co in s.companies:
            k=co.key+'.dot'
            x,y,r=points[k]
            exact=100*(co.own.hits/co.own.size-co.other.hits/co.other.size)
            check(abs(y-(zero-scale*exact))<.6, 'G2 raw dot '+co.key)
            check((y>zero)==(exact<0),'G2 negative direction')
            check(card.colors[k]==(ACCENT if co==s.first else BODY), 'G2 highlighted member')
            check(co.ref in elements[k][5], 'G2 cell reference')
        for (k,(x,y,r)),(l,(u,v,q)) in combinations(points.items(),2):
            check(math.hypot(x-u,y-v)>r+q, 'overlapping G2 dots '+k+' / '+l)
    else:
        check(kinds['slope']==len(s.companies) and kinds['dot']==2*len(s.companies),'G3 company count')
        xl,y0,xr,_,_=card.marks['grid.0'][1]
        y100=card.marks['grid.100'][1][1]
        check(xl<xr and y100<y0, 'G3 axis order')
        for co in s.companies:
            key=co.key+'.slope'
            expected=[]
            for side,px in [('other',xl),('own',xr)]:
                g=getattr(co,side)
                expected.extend([px,y0+(y100-y0)*g.hits/g.size])
                tip=points[co.key+'.'+side+'.dot']
                check(g.count in elements[key][4] and co.ref in elements[key][5], 'G3 source bases')
                check(math.dist(expected[-2:],tip[:2])<.001, 'G3 endpoint '+co.key+' '+side)
            check(math.dist(card.marks[key][1][:4],expected)<.001,'G3 two bases '+co.key)
            check(card.colors[key]==(ACCENT if co==s.first else MUTED),'G3 highlighted company')
    for k,(x,y,r) in points.items():
        sample=img.getpixel((round(x),round(y)))
        check(max(abs(a-b) for a,b in zip(sample,ImageColor.getrgb(card.colors[k])))<=3,
              'pixel center '+k)


def inspect(card,study,img):
    check(img.size==(W,H) and H/W<=1.25,'picture shape')
    check(img.getpixel((0,0))==ImageColor.getrgb(PAPER),'paper')
    labels(card,study)
    layout(card)
    marks(card,study,img)
    print('PASS ',card.ident, 'labels, sources, margins, intersections, scales, dots and colors')


def check_html(html,pixels,ident,study):
    src=html.decode()
    found=re.findall(r'<img [^>]*?alt="([^"]+)" src="data:image/png;base64,([^"]+)"',src)
    check(len(found)==1 and base64.b64decode(found[0][1],validate=True)==pixels, 'embedded picture '+ident)
    check(study.first.own.count in found[0][0] and study.first.other.count in found[0][0],
          'alt text bases '+ident)
    filing_method(found[0][0],'alt text '+ident)
    check(re.findall(r'<title>(.*?)</title>',src)==[found[0][0]],'title differs from alt text '+ident)
    details=unescape(src.split('<details>',1)[-1].split('<table>',1)[0])
    filing_method(details,'caption '+ident)
    check('fields reversed' in details,'reversed fields in caption '+ident)
    if ident!='g1':
        check('two PACs apiece for AT&T and JPMorgan Chase' in details,'combined PACs '+ident)
    table_rows=re.findall('<tr>(.*?)</tr>',src)
    cos=(study.first,study.middle) if ident=='g1' else study.companies
    if ident=='g0':
        cos=recipient_rows(study)
        check('vertical tick' in details and 'PAC recipients' in details,'G0 HTML legend')
        check(f'{cos[1].name} came next by share at {cos[1].own.count} ({cos[1].own.percent})' in found[0][0],
              'G0 HTML runner-up')
    check(len(table_rows)==len(cos)+1,'table row count '+ident)
    for co,raw in zip(cos,table_rows[1:]):
        cells=[unescape(z) for z in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',raw)]
        check(cells==[co.name, f'{co.own.count} ({co.own.percent})',
                      f'{co.other.count} ({co.other.percent})', co.signed], 'HTML bases '+ident+' '+co.key)


def compare(objects,published):
    for name,b in objects.items():
        check(len(b)<6000000,'file over 6 MB '+name)
        p=published/name
        if name=='elements.tsv':
            rows=table(p)
            selected=[r.values() for r in rows if r['figure'] in FIGURES]
            actual=tsv(tuple(rows[0]),selected)
        elif name=='claims.tsv':
            rows=table(p)
            claims=[r for r in rows if ROWS in r['rests_on']]
            check(len(claims)==4,'gap claims count')
            filing_method(claims[0]['claim'],'Anthropic claim')
            filing_method(claims[3]['claim'],'G0 claim')
            selected=[r.values() for r in claims]
            actual=tsv(tuple(rows[0]),selected)
        elif name==SHARE_ORDER:
            check_share_table(table(p))
            actual=p.read_bytes()
        else:
            actual=p.read_bytes()
        check(actual==b,'file does not reproduce '+name)
    print('PASS ',len(objects),'artifacts, byte for byte including the G rows of the shared tables')


def controls(s,objects):
    # Draw the wrong number directly. These faults reach the actual type renderer.
    original=Card.text
    def changed(draw,field,wrong):
        def change(self,k,words,*args,**kw):
            return original(self,k,wrong if k==field else words,*args,**kw)
        with patch.object(Card,'text',change):
            labels(draw(s),s)
    for draw,key,wrong,message in ((g0,'google.count','109 of 262','G0 row google'),
                                   (g0,'anthropic.percent','86%','G0 row anthropic'),
                                   (g0,'comparison','None of the other 18 reached half.','G0 comparison scope'),
                                   (g1,'title.1','75 of 87 AnthroPAC recipients','G1 headline'),
                                   (g2,'google.gap','+17','G2 printed gap google'),
                                   (g3,'a.own.count','74 of 88','G3 bases own')):
        expect_fault(draw.__name__+' wrong printed number',message,lambda:changed(draw,key,wrong))
    c=g0(s)
    im=c.image()
    def change_mark(key,coords):
        kind,old=c.marks[key]
        try:
            c.marks[key]=(kind,coords)
            marks(c,s,im)
        finally:
            c.marks[key]=(kind,old)
    x,y,end,_,height=c.marks['google.bar'][1]
    span=c.marks['google.track'][1][2]-x
    expect_fault('bar drawn from rounded label','G0 exact bar google',
                 lambda:change_mark('google.bar',(x,y,x+.41*span,y,height)))
    x1,lo,_,hi,width=c.marks['pfizer.tick'][1]
    expect_fault('outside tick moved inside','G0 exact tick pfizer',
                 lambda:change_mark('pfizer.tick',(x1-8,lo,x1-8,hi,width)))
    x1,lo,_,hi,width=c.marks['att.separator'][1]
    expect_fault('obscured bar end','G0 marker clearance att',
                 lambda:change_mark('att.separator',(x1,lo,x1,hi+18,width)))
    x,y,end,_,height=c.marks['comcast.bar'][1]
    expect_fault('companies tied after rounding reversed','G0 printed order',
                 lambda:change_mark('comcast.bar',(x,y+70,end,y+70,height)))
    rows=[line.split('\t') for line in objects[SHARE_ORDER].decode().splitlines()]
    order=[dict(zip(rows[0],v,strict=True)) for v in rows[1:]]
    check_share_table(order)
    order[1]['share_rank']=order[1]['gap_rank']
    expect_fault('gap rank in share column','G0 share table row 2',lambda:check_share_table(order))
    page=objects['figure_g0.html'].replace(b'67 of 271 (',b'67 of 272 (',1)
    expect_fault('wrong other-member denominator','HTML bases g0 google',
                 lambda:check_html(page,objects['figure_g0.png'],'g0',s))
    c=g1(s)
    im=c.image()
    c.colors['anthropic.own.074']=FAINT_DOT
    expect_fault('one fewer highlighted member','G1 color',lambda:marks(c,s,im))
    c.marks.pop('amazon.other.272')
    expect_fault('one fewer denominator dot','G1 denominator',lambda:marks(c,s,im))
    c.boxes['guide']=c.boxes['title.1']
    expect_fault('text collision','text collision',lambda:layout(c))
    c=g2(s)
    im=c.image()
    typ,(x,y,r)=c.marks['pfizer.dot']
    c.marks['pfizer.dot']=(typ,(x,y-22,r))
    expect_fault('negative above zero','G2 raw dot pfizer',lambda:marks(c,s,im))
    c=g3(s)
    im=c.image()
    typ,(x,y,z,w,t)=c.marks['amazon.slope']
    c.marks['amazon.slope']=(typ,(x,y,z,w+1,t))
    expect_fault('wrong second base','G3 two bases amazon',lambda:marks(c,s,im))
    c.boxes['a.oth.count']=(310,1180,670,1230)
    expect_fault('slope crosses label','text over mark',lambda:layout(c))
    page=objects['figure_g3.html'].replace(b'66 of 261 (',b'66 of 262 (',1)
    expect_fault('wrong accessible count','HTML bases g3 amazon',
                 lambda:check_html(page,objects['figure_g3.png'],'g3',s))
    page=objects['figure_g1.html'].replace(b' or occupation',b'')
    expect_fault('missing occupation','employee matching method in alt text',
                 lambda:check_html(page,objects['figure_g1.png'],'g1',s))
    page=objects['figure_g2.html'].replace(b'spelling variants',b'company suffixes')
    expect_fault('missing spelling variants','employee matching method in alt text',
                 lambda:check_html(page,objects['figure_g2.png'],'g2',s))
    page=objects['figure_g3.html'].replace(b'fields reversed',b'fields filled')
    expect_fault('missing reversed fields','reversed fields in caption',
                 lambda:check_html(page,objects['figure_g3.png'],'g3',s))


def run(published,proofs=False):
    s=load()
    sources(s)
    objects=build(s,proofs,verify=inspect)
    for name in FIGURES:
        check_html(objects['figure_'+name+'.html'],objects['figure_'+name+'.png'],name,s)
    print('PASS  Embedded pictures, alt text and both bases in all four tables')
    compare(objects,published)
    controls(s,objects)
    print('PASS  All printed-number and regression controls refused')
    return objects


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compare',type=Path,default=ROOT,help='directory of generated figures and tables')
    p.add_argument('--proofs',action='store_true',help='also compare reductions under proofs/')
    args=p.parse_args()
    run(args.compare,args.proofs)

if __name__=='__main__':
    main()
