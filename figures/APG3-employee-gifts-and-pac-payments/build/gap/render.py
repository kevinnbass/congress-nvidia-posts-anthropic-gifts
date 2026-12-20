"""Build G0 through G3 from the frozen counts in record/. One isolated new output directory."""
import argparse
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from data import RANKED, RANKS, RULES, load, tsv, check
from art import Card, ELEMENTS, W, H, LEFT, RIGHT, SERIF, INK, BODY, MUTED, HAIR, PAPER, ACCENT, EMPHASIS, FAINT_DOT
from art import BOLD, KICKER, MEDIUM, LABEL
from PIL import Image

CLAIM_HEADER = ('claim','rests_on')
SHARE_ORDER = 'record/g_share_order.tsv'
SHARE_HEADER = ('share_rank','company','pac_recipients','with_1000_or_more','share_own_pac_recipients',
                'other_members','with_1000_or_more_others','share_other_members','gap_rank')
MATCHING = ('The study identified employees by matching company names, including spelling variants, '
            'in the employer or occupation field of FEC filings.')


def recipient_order(study):
    """Same eligible companies as OP1. Sort the exact recipient fractions for this view."""
    ordered=tuple(sorted(study.companies,key=lambda co:co.own.share,reverse=True))
    check(ordered[0]==study.first and ordered[0].own.share>=50 and ordered[1].own.share<50,
          'G0 half comparison')
    return ordered


def share_order_table(study):
    """Show the counts behind both shares. The final column keeps the distinct OP1 gap rank."""
    gap_rank={co.key:i for i,co in enumerate(study.companies,1)}
    return tsv(SHARE_HEADER,(
        (i,co.key,co.own.size,co.own.hits,f'{float(co.own.share):.4f}',
         co.other.size,co.other.hits,f'{float(co.other.share):.4f}',gap_rank[co.key])
        for i,co in enumerate(recipient_order(study),1)))


def g0(study):
    c=Card('g0')
    c.masthead(study)
    companies=recipient_order(study)
    first=companies[0]
    c.title([f'{first.own.count} AnthroPAC recipients also got',
             f'at least {study.money} from Anthropic employees.'],[187,276],84,first.ref+' own, M1')
    c.text('comparison',f'None of the other {len(companies)-1} ranked companies reached half.',
           LEFT,366,57,weight=BOLD,color=EMPHASIS,ref=RANKED+' share_own_pac_recipients')
    c.text('guide',f'Employee gifts to linked committees, {study.money} or more in total.',
           LEFT,439,51,color=BODY,ref=RULES+' rules 4 and 5')
    c.line('key.bar',LEFT,511,LEFT+98,511,BODY,26,RANKED+' own','PAC recipients','sample')
    c.text('key.own','Members its PAC gave to',LEFT+125,511,50,weight=LABEL,ref=RANKED+' own')
    c.line('key.tick',970,493,970,529,INK,8,RANKED+' other','Other members','sample')
    c.text('key.other','Other members',1000,511,50,weight=LABEL,ref=RANKED+' other')
    start,end=540,1220
    def position(share):
        return start+(end-start)*float(share)/100
    for tick in (0,50,100):
        c.text('axis.'+str(tick),f'{tick}%',position(tick),579,44,side='center',weight=MEDIUM,
               color=BODY,ref=RANKED+' percentage scale')
    c.text('column.company','Company',LEFT,579,44,weight=LABEL,color=BODY,ref=RANKED+' company')
    c.text('column.own','PAC recipients',RIGHT,579,44,weight=LABEL,color=BODY,side='right',ref=RANKED+' own')
    c.line('axis.half',position(50),615,position(50),1640,HAIR,3,RANKED+' own','50%','grid')
    for i,co in enumerate(companies):
        y=641+i*64.5
        active=co==first
        fg=EMPHASIS if active else INK
        bar=ACCENT if active else BODY
        k=co.key+'.'
        c.text(k+'company',co.name,LEFT,y,51,weight=BOLD if active else MEDIUM,
               color=fg,width=430,ref=co.ref)
        c.line(k+'track',start,y,end,y,HAIR,4,co.ref+' both shares','0% to 100%','track')
        c.line(k+'bar',start,y,position(co.own.share),y,bar,27,co.ref+' own',
               f'{co.own.count} ({float(co.own.share):.6f}%)','bar')
        x=position(co.other.share)
        # Keep the lower strip of every bar intact, even when the two shares nearly coincide.
        c.line(k+'separator',x,y-31,x,y+5,PAPER,16,co.ref+' other',co.other.count,'separator')
        c.line(k+'tick',x,y-31,x,y+5,INK,8,co.ref+' other',
               f'{co.other.count} ({float(co.other.share):.6f}%)','tick')
        c.text(k+'count',co.own.count,1532,y,49,weight=BOLD if active else MEDIUM,side='right',
               color=EMPHASIS if active else BODY,width=286,ref=co.ref+' own')
        c.text(k+'percent',co.own.percent,RIGHT,y,54,weight=BOLD,color=fg,side='right',
               width=155,ref=co.ref+' own')
    c.foot(study)
    return c


def g1(study):
    c = Card('g1')
    c.masthead(study)
    a, b = study.first, study.middle
    c.title([f'{a.own.count} AnthroPAC recipients',
             f'also got at least {study.money} from',
             'Anthropic employees.'], [202,309,416],103,a.ref+' own, M1')
    c.text('guide','Each dot is a member. Gifts went to linked committees.',LEFT,520,55,weight=MEDIUM,ref=RULES+' rules 1 and 4')
    c.circle('key.hit',LEFT+18,595,16,ACCENT,RULES+' rule 5','employee total meets M1')
    c.text('key.label',f'{study.money} or more in total from employees',LEFT+57,595,48,weight=LABEL,color=BODY,
           width=1010,ref=RULES+' rule 5')
    c.circle('key.low',1234,595,16,FAINT_DOT,RULES+' rule 5','employee total below M1')
    c.text('key.low.label','Less or none',1272,595,48,weight=LABEL,color=BODY,width=442,ref=RULES+' rule 5')
    c.rule('split.top',655)
    c.rule('split.middle',1136)
    for co,t,y in ((a,'a',718),(b,'b',1200)):
        c.text(t+'.name',co.name,LEFT,y,70,face=SERIF,weight=BOLD,ref=co.ref)
    c.text('b.selection',f'Middle of the other {len(study.companies)-1} companies by gap',RIGHT,1200,48,side='right',
           weight=MEDIUM,width=1170,color=BODY,ref=RANKS+' middle=yes')
    # Equal-size dots. Fill down a column before starting the next. Empty spaces at the end are unoccupied.
    for co,side,cy,nrows in [(a,'own',833,2),(a,'other',1002,10),(b,'own',1341,6),(b,'other',1537,6)]:
        group=getattr(co,side)
        base=co.key+'.'+side
        ref=co.ref+' '+side
        label='Members its PAC gave to' if side=='own' else 'Other members'
        c.text(base+'.label',label,LEFT,cy-41,46,weight=LABEL,color=BODY,width=565,ref=ref)
        c.text(base+'.count',group.count,LEFT,cy+34,79,face=SERIF,weight=BOLD,width=397,small=70,ref=ref)
        c.text(base+'.percent',group.percent,646,cy+34,64,weight=BOLD,side='right',color=EMPHASIS,width=166,ref=ref)
        x0=711
        pitchx=(RIGHT-12-x0)/((group.size-1)//nrows)
        for i in range(group.size):
            col,row=divmod(i,nrows)
            x=x0+col*pitchx
            y=cy+(row-(nrows-1)/2)*23
            hit=i<group.hits
            c.circle(f'{base}.{i+1:03d}',x,y,8.6,ACCENT if hit else FAINT_DOT,
                     ref+f' ordinal={i+1}', 'M1 reached' if hit else 'below M1 or none')
    c.foot(study)
    return c


def g2(study):
    c = Card('g2')
    c.masthead(study)
    a = study.first
    c.title(['Anthropic had the widest gap',f'among {len(study.companies)} companies.'],[209,315],104,RANKED+' ranked by gap')
    c.text('guide.1','For every 100 members a company’s PAC gave to, how many',LEFT,416,55,small=50,
           color=BODY,ref=RULES+' rules 4, 5 and 7')
    c.text('guide.2',f'more had at least {study.money} in total from its employees than',LEFT,483,55,small=50,
           color=BODY,ref=RULES+' rules 4, 5 and 7')
    c.text('guide.3','among 100 other members?',LEFT,550,55,small=50,color=BODY,ref=RULES+' rules 4, 5 and 7')
    # One upright axis. Dot heights use the exact differences before rounding.
    xaxis=900
    zero=1546
    step=16.15
    y_at=lambda v: zero-float(v)*step
    last=y_at(a.gap)
    for tick in (50,40,30,20,10,0):
        y=y_at(tick)
        label=f'+{tick}' if tick else '0'
        c.line('axis.to.'+str(tick),xaxis,last,xaxis,y-32,HAIR,5,value='members per 100',kind='axis')
        c.text('tick.'+str(tick),label,xaxis,y,44,color=BODY if tick else INK,
               side='center',weight=MEDIUM if tick else BOLD,ref=RANKED+' gap axis')
        last=y+32
    c.line('axis.end',xaxis,last,xaxis,1620,HAIR,5,value='members per 100',kind='axis')
    for side in (-1,1):
        c.line('axis.zero.'+str(side),xaxis+side*25,zero,xaxis+side*57,zero,INK,4,value='0',kind='tick')
    c.text('a.name',a.name,LEFT,680,77,weight=BOLD,color=EMPHASIS,ref=a.ref)
    c.text('a.gap',a.signed,LEFT,845,242,face=SERIF,weight=BOLD,color=EMPHASIS,width=690,ref=a.ref+' gap_points')
    c.text('a.unit','per 100 members',LEFT,1005,58,weight=KICKER,width=709,ref=a.ref+' gap_points')
    c.line('a.leader',510,680,xaxis,y_at(a.gap),ACCENT,4,a.ref+' gap_points',kind='leader')
    c.circle('anthropic.dot',xaxis,y_at(a.gap),23,ACCENT,a.ref+' gap_points',f'{float(a.gap):.6f}')
    for i,(group,side,y) in enumerate(((a.own,'PAC recipients',712),(a.other,'Other members',912))):
        prefix='a.group.'+str(i)
        c.text(prefix+'.share',f'{group.count}  ({group.percent})',RIGHT,y,61,weight=BOLD,side='right',
               color=INK,width=634,ref=a.ref+' '+side)
        c.text(prefix+'.label',side,RIGHT,y+72,54,color=BODY,side='right',ref=a.ref+' '+side)
    for idx,co in enumerate(study.companies[1:]):
        side = -1 if idx%2==0 else 1
        y=y_at(co.gap)
        ly=(1116 if side<0 else 1152)+(idx//2)*71
        lx=xaxis+side*155
        dx=xaxis+side*72
        key=co.key
        ref=co.ref+' gap_points'
        c.line(key+'.link',lx+side*(-18),ly,dx,y,MUTED,3,ref,kind='leader')
        c.line(key+'.tick',dx,y,xaxis+side*51,y,HAIR,3,ref,kind='guide')
        c.circle(key+'.dot',dx,y,9.1,BODY,ref,f'{float(co.gap):.6f}')
        c.text(key+'.company',co.name,LEFT if side<0 else RIGHT,ly,55,small=50,
               side='left' if side<0 else 'right',weight=MEDIUM,width=500,ref=co.ref)
        c.text(key+'.gap',co.signed,lx,ly,55,side='right' if side<0 else 'left',weight=BOLD,width=125,ref=ref)
    c.foot(study)
    return c


def g3(study):
    c = Card('g3')
    c.masthead(study)
    a=study.first
    c.title([f'Of {len(study.companies)} companies, Anthropic', 'had the biggest gap.'],[210,319],106,RANKED+' ranked by gap')
    c.text('question.1','What share of each group received a total of at least',LEFT,435,58,
           color=BODY,ref=RULES+' rules 4, 5 and 7')
    c.text('question.2',f'{study.money} from that company’s employees?',LEFT,506,58,
           color=BODY,ref=RULES+' rules 4, 5 and 7')
    c.rule('top.border',570)
    c.text('left.group','Other members',LEFT,638,60,weight=BOLD,ref=RANKED+' other_members')
    c.text('right.group','Members its PAC gave to',RIGHT,638,60,weight=BOLD,side='right',ref=RANKED+' pac_recipients')
    xl,xr=270,1528
    y_at=lambda v: 1583-8.28*float(v)
    for n in range(0,101,25):
        y=y_at(n)
        c.line(f'grid.{n}',xl,y,xr,y,HAIR,3,RANKED+' share axis',str(n),'grid')
        c.text(f'gridlabel.{n}',f'{n}%',xl-45,y,46,color=MUTED,side='right',ref=RANKED+' share axis')
    for i,x in enumerate([xl,xr]):
        c.line(f'column.{i}',x,y_at(100),x,y_at(0),HAIR,3)
    for co in reversed(study.companies):
        active=co==a
        hue=ACCENT if active else MUTED
        y0,y1 = y_at(co.other.share),y_at(co.own.share)
        c.line(co.key+'.slope',xl,y0,xr,y1,hue,15 if active else 4,co.ref+' both shares',
               f'{co.other.count} ({float(co.other.share):.6f}%) to {co.own.count} ({float(co.own.share):.6f}%)',kind='slope')
        for x,y,side in ((xl,y0,'other'),(xr,y1,'own')):
            c.circle(co.key+'.'+side+'.dot',x,y,24 if active else 8,hue,co.ref+' '+side,
                     f'{getattr(co,side).count} ({float(getattr(co,side).share):.6f}%)')
    c.text('a.name','Anthropic',312,865,73,face=SERIF,color=EMPHASIS,weight=BOLD,ref=a.ref)
    c.text('a.oth.percent',a.other.percent,308,1035,121,face=SERIF,color=EMPHASIS,weight=BOLD,ref=a.ref+' other')
    c.text('a.oth.count',a.other.count,310,1121,58,weight=BOLD,ref=a.ref+' other')
    c.text('a.own.percent',a.own.percent,1500,1035,121,face=SERIF,color=EMPHASIS,weight=BOLD,side='right',
           ref=a.ref+' own')
    c.text('a.own.count',a.own.count,1500,1121,58,weight=BOLD,side='right',ref=a.ref+' own')
    c.line('legend.line',722,808,813,808,MUTED,5,RANKED+' excluding anthropic',kind='sample')
    c.text('legend.peers',f'{len(study.companies)-1} other companies',842,808,48,weight=MEDIUM,color=BODY,
           ref=RANKED+' excluding anthropic')
    c.foot(study)
    return c


def claims(study):
    a,b=study.first,study.middle
    runner=recipient_order(study)[1]
    return [
        (f'Committees linked to {a.own.count} AnthroPAC recipients and {a.other.count} other members '
         f'received at least {study.money} in total from Anthropic employees. {MATCHING}',
         a.ref+' all tied committees, A, M1'),
        (f'For Amazon, the corresponding counts are {b.own.count} and {b.other.count}. Amazon ranks in the middle of the {len(study.companies)-1} other companies by gap.',
         b.ref+', '+RANKS+' middle=yes'),
        (f'Anthropic has the widest gap among {len(study.companies)} companies. Per 100 members, the difference is about {round(a.gap)} for Anthropic and {round(study.companies[1].gap)} for {study.companies[1].name}, which comes next.',
         RANKED+' gap_points and place, '+a.ref),
        (f'The study counts {a.own.size} AnthroPAC recipients after refunds. Committees linked to '
         f'{a.own.count} ({a.own.percent}) received at least {study.money} in total from Anthropic employees. '
         f'None of the other {len(study.companies)-1} ranked companies reached half. '
         f'{runner.name} came next by share at {runner.own.count} ({runner.own.percent}). '
         f'More {runner.name} PAC recipients met the threshold than AnthroPAC recipients. {MATCHING}',
         RANKED+' share_own_pac_recipients, all tied committees, A, M1')
    ]


def html(card,study,pixels):
    a,b=study.first,study.middle
    statement=claims(study)
    alt=statement[0][0]+' '+statement[1 if card.ident=='g1' else 2][0]
    caption=(
        f'The study counts gifts to committees linked to the {study.roster} members of Congress serving on '
        f'November {study.roster_date.day}, {study.roster_date.year}. It includes campaigns, leadership PACs and joint fundraisers. '
        f'For each group, the table counts members whose linked committees received at least {study.money} '
        f'in total from the company’s employees. {MATCHING} This includes filings with the two fields reversed. '
        'Each company is compared with its own PAC. '
        + ('The study combined two PACs apiece for AT&T and JPMorgan Chase. ' if card.ident!='g1' else '') +
        'Rank and differences use the original fractions before rounding. The overlap alone cannot establish coordination.'
    )
    desc={'g1':'One dot per member, shown in groups without individual identities. The darker dots mark totals at or above the threshold.',
          'g2':'Each dot represents one company. Its height is the difference per 100 members, with negative numbers below zero.',
          'g3':'One line per company links the share among other members on the left to the share among PAC recipients on the right. The two groups refer to the same period.'}
    groups=(a,b) if card.ident=='g1' else study.companies
    if card.ident=='g0':
        groups=recipient_order(study)
        alt=statement[3][0]+f' Among the other members, the Anthropic count was {a.other.count} ({a.other.percent}).'
        desc['g0']=('The bar shows the share of each company’s PAC recipients whose linked committees reached '
                    'the employee gift threshold. The vertical tick shows the share of other members who met '
                    'the same test. Companies appear in descending order by the first share before rounding. '
                    'The original study ranked companies by the difference between the shares. '
                    'The tick falls beyond the bar for Walmart and Pfizer.')
    data=''.join(f'<tr><th scope="row">{escape(co.name)}</th><td>{co.own.count} ({co.own.percent})</td>'
                 f'<td>{co.other.count} ({co.other.percent})</td><td>{co.signed}</td></tr>' for co in groups)
    css='body{margin:0 auto;max-width:1800px;background:'+PAPER+';color:'+INK+';font:1rem/1.5 system-ui,sans-serif}img{display:block;width:100%;height:auto}details{max-width:55rem;padding:1.25em;margin:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{border-bottom:1px solid '+HAIR+';text-align:left;padding:.55em .3em}summary{cursor:pointer;font-weight:bold}@media(max-width:520px){table{font-size:.8rem}}'
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(alt)}</title><style>{css}</style></head><body><main>'
            f'<img width="{W}" height="{H}" alt="{escape(alt)}" src="data:image/png;base64,{b64encode(pixels).decode()}">'
            f'<details><summary>Read the figures in a table</summary><p>{escape(desc[card.ident])}</p><p>{escape(caption)}</p>'
            f'<table><thead><tr><th scope="col">Company</th><th scope="col">Its PAC’s recipients</th>'
            f'<th scope="col">Other members</th><th scope="col">Gap per 100</th></tr></thead><tbody>{data}</tbody></table>'
            f'<p>{" ".join(escape(row[3]) for row in card.elements if row[1].startswith("foot.") and row[2]=="text")}</p>'
            '</details></main></body></html>\n').encode()


def png(img):
    f=BytesIO()
    img.save(f,'PNG',compress_level=7)
    return f.getvalue()


def build(study,proofs=False,verify=None):
    objects={}
    elements=[]
    for draw in [g0,g1,g2,g3]:
        card=draw(study)
        img=card.image()
        key='figure_'+card.ident
        pic=png(img)
        objects[key+'.png']=pic
        objects[key+'.html']=html(card,study,pic)
        elements.extend(card.elements)
        if proofs:
            for w in (390,430,1200):
                objects[f'proofs/{key}_{w}.png']=png(img.resize((w,round(w*H/W)),Image.Resampling.LANCZOS))
        if verify:
            verify(card,study,img)
        print(f'{card.ident} · {len(card.boxes)} labels · smallest {min(card.sizes.values())*390/W:.2f}px at 390 · {len(card.marks)} marks including keys and rules')
        del card
    objects['elements.tsv']=tsv(ELEMENTS,elements)
    objects['claims.tsv']=tsv(CLAIM_HEADER,claims(study))
    objects[SHARE_ORDER]=share_order_table(study)
    return objects


def save(out,objects):
    out.mkdir(parents=True,exist_ok=False)
    for name,data in objects.items():
        path=out/name
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:
            f.write(data)
        check(path.read_bytes()==data,'read-back mismatch: '+name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path,help='new folder, never an existing folder')
    p.add_argument('--proofs',action='store_true',help='also write 390, 430 and 1200 px reductions')
    args=p.parse_args()
    if args.out.exists():
        p.error('output already exists')
    save(args.out,build(load(),args.proofs))
    print('Wrote and checked',args.out)
if __name__=='__main__':
    main()
