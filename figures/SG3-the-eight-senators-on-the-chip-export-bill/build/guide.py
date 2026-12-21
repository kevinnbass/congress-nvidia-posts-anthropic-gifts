"""Recreate the source index, claim references and earlier-amendment comparison."""
import argparse
import csv
import hashlib
import io
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction
from math import comb
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
B='record/bill/'
M='record/money/'
A='record/art/'

def need(ok,reason):
    if not ok:
        raise ValueError(reason)

def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def table(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def output(head,rows):
    b=io.StringIO()
    w=csv.writer(b,delimiter='\t',lineterminator='\n')
    w.writerow(head.split())
    for row in rows:
        need(len(row)==len(head.split()) and all(str(v).strip() for v in row),'column count or missing value')
        w.writerow(row)
    return b.getvalue().encode('utf-8')

def two_sided(a,b,c,d):
    """Fisher test with fixed margins. Include all tables no more probable than the observed one."""
    positives=a+c
    others=b+d
    n=a+b
    weights={i:comb(positives,i)*comb(others,n-i)
             for i in range(max(0,n-others),min(positives,n)+1)}
    need(sum(weights.values())==comb(positives+others,n),'fixed margins')
    return Fraction(sum(w for w in weights.values() if w<=weights[a]),sum(weights.values()))

def roles(out,roster):
    senate=B+'senators_cfm.xml'
    senators=ET.parse(ROOT/senate).findall('member')
    ids=[x.findtext('bioguide_id') for x in senators]
    need(len(set(ids))==len(ids)==100 and all(ids),'Senate directory')
    bill={r['bioguide'] for r in roster if r['document']=='S.6088'}
    events=table(B+'amendments.tsv')
    earlier={r['bioguide'] for r in events if r['date']<'2026-09-03'}
    need(len(earlier)==22 and (bill|earlier)<=set(ids),'earlier roster')
    h=[digest(x) for x in (senate,B+'CARD_ROSTER.tsv',B+'amendments.tsv')]
    proof=[]
    for x,k in zip(senators,ids):
        matches=[r['amendment'] for r in events if r['bioguide']==k and r['date']<'2026-09-03']
        proof.append([k,x.findtext('first_name'),x.findtext('last_name'),x.findtext('state'),
                      int(k in bill),int(k in earlier),', '.join(matches) or 'NA',*h])
    out['record/senators.tsv']=output('bioguide first last state on_bill earlier_role amendments directory_sha256 roster_sha256 amendment_table_sha256',proof)
    a=len(bill&earlier)
    b=len(bill-earlier)
    c=len(earlier-bill)
    d=len(set(ids)-bill-earlier)
    need((a,b,c,d)==(8,0,14,78),'earlier amendment comparison')
    p=two_sided(a,b,c,d)
    need(p==two_sided(c,d,a,b)==Fraction(17,9893030),'two-sided probability')
    need(two_sided(4,4,4,4)==1 and two_sided(4,0,0,4)==Fraction(1,35),'Fisher controls')
    source=hashlib.sha256(out['record/senators.tsv']).hexdigest()
    out['record/comparison.tsv']=output('directory_date before group with_role without_role total fraction test two_sided_p source sha256',[
        ['2026-11-26','2026-09-03',g,x,y,x+y,f'{x}/{x+y}','Fisher',str(p),'senators.tsv',source]
        for g,x,y in [('S.6088',a,b),('Rest of Senate directory',c,d)]])

def link(roster):
    names=table(M+'recipients.tsv')
    columns=['member_key','bioguide','member_name','role','role_url','role_sha256']
    keys=['member','bioguide','name','role','url','sha256']
    bill=[tuple(r[k] for k in columns) for r in roster]
    receipts=[tuple(r[k] for k in keys) for r in names]
    need(len(set(bill))==12 and sorted(bill)==sorted(receipts),'money and legislative recipients')
    individuals=table(M+'individuals.tsv')
    need(Counter(x['method'] for x in individuals)=={'direct':384,'adjustment':11,'joint allocation':39},'personal items')
    joint=[x for x in individuals if x['method']=='joint allocation']
    need(len({x['transfer'] for x in joint})==20,'parent transfers')
    figures=table(M+'JUNE_MEMBER.tsv')
    listed={x['member_keys']:D(x['anthropic_employer_total']) for x in figures if ' ' not in x['member_keys']}
    senate={r['member_key'] for r in roster if r['document']=='S.6088'}
    need([k for k in senate if listed[k]==max(listed[x] for x in senate)]==['ricketts'],'largest of the eight')
    conflict=table(M+'amendments.tsv')
    changed=[r for r in conflict if r['member']=='ricketts' and r['latest_group']=='openai']
    need(len(changed)==7 and sum(D(x['usd']) for x in changed)==15750,'OpenAI changes')
    return names

def sources():
    items=[]
    for x in table(B+'originals.tsv'):
        p=B+x['file']
        need(digest(p)==x['sha256'],'government source '+p)
        desc=x['description'] if x['source']!='senators' else 'Senate directory for identities and comparison with other senators'
        items.append([x['source'],desc,x['address'],x['accessed_utc'],x['sha256'],p])
    for x in table(B+'statements.tsv'):
        if x['item'] in ('letter_open','essay_request'):
            items.append([x['source'],x['document'],x['address'],x['accessed_utc'],x['sha256'],B+'statements.tsv'])
    reports={x['file']:x['archive_day'] for x in table(M+'reports.tsv')}
    files={}
    for x in table(M+'source_rows.tsv'):
        key=x['file']
        value=(x['url'],x['sha256'])
        need(files.setdefault(key,value)==value,'report address or digest')
    need(len(files)==644,'FEC source count')
    for k,(url,h) in sorted(files.items()):
        items.append(['FEC-'+k,'FEC filing '+k,url,reports.get(k,'See form'),h,M+'source_rows.tsv'])
    master=table(M+'master_search.tsv')[0]
    items.append(['CM','FEC committee master for 2025–26',master['url'],'2025–26 cycle',master['sha256'],M+'master_search.tsv'])
    patterns=table(M+'employers.tsv')
    old=patterns[0]
    url='https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/blob/ffedcffee672c63c081a67e9cbb395da82952fb2/'+old['source']
    items.append(['Patterns','Employer patterns used in this study',url,'ffedcff',old['sha256'],M+'employers.tsv'])
    coverage=table(M+'committees.tsv')
    file,h=coverage[0]['source'],coverage[0]['sha256']
    need(all((x['source'],x['sha256'])==(file,h) for x in coverage),'committee source')
    items.append(['Coverage','Campaign, leadership and joint committees',url.removesuffix(old['source'])+file,'ffedcff',h,M+'committees.tsv'])
    need(len(items)==len({x[0] for x in items})==661,'source index')
    return output('source_id what address access_or_archive_day_or_edition sha256 held_file_or_extract',items)

def elements():
    inputs=table(M+'chart.tsv')
    refs={(x['group'],x['field']):str(i) for i,x in enumerate(inputs,2)}
    result=[]
    for file in ('bounds','marks'):
        path=A+file+'.tsv'
        source=digest(path)
        for n,r in enumerate(table(path),2):
            k=r['id']
            ref='Typography or rule'
            if k in ('kicker','chamber','intro_1','intro_2','sources','passage'):
                ref=B+'actions.tsv and '+B+'CARD_ROSTER.tsv'
                if k=='sources':
                    ref+=' and '+M+'source_rows.tsv'
            elif k in ('period','scope','gifts','anthropic_label','others_label','head_1','head_2','reversal','direct_key','joint_key'):
                ref=M+'chart.tsv and '+M+'employers.tsv'
            elif k.startswith('pac_'):
                ref=M+'company_pacs.tsv and '+M+'JUNE_FIRMS.tsv'
            pair=None
            if k in ('pac_a_value','pac_b_value'):
                pair=('anthropic' if k=='pac_a_value' else 'others','own_net_including_allocations')
            if k.startswith(('anthropic_','others_')) and not k.endswith('label'):
                side,col=k.split('_')
                pair=side,{'total':'net_recorded','direct':'direct','joint':'allocated_to_own'}[col]
            if pair:
                idx=refs[pair]
                ref=M+'chart.tsv line '+idx
                x=inputs[int(idx)-2]
                need(r.get('text')==x['rounded'] if file=='bounds' else D(r['usd'])==D(x['usd']),'display '+k)
            value=r.get('text') or (r['usd'] if r['usd']!='NA' else r['color'])
            result.append([file+'.'+k,file,n,value,ref,path,source])
    need(len(result)==len(set(x[0] for x in result))==38,'picture elements')
    return output('element_id part line text_or_value evidence coordinates sha256',result)

def guide():
    out={}
    roster=table(B+'CARD_ROSTER.tsv')
    link(roster)
    roles(out,roster)
    out['sources.tsv']=sources()
    out['elements.tsv']=elements()
    quotes=table(B+'statements.tsv')
    out['quotes.tsv']=output('quotation source_id place_in_source record sha256',
        [[r['passage'],r['source'],r['locator'],B+'statements.tsv',r['sha256']] for r in quotes])
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--outdir',type=Path)
    opt=p.parse_args()
    out=guide()
    if opt.outdir is not None:
        opt.outdir.mkdir(parents=True,exist_ok=False)
    for name,content in out.items():
        if opt.outdir is not None:
            path=opt.outdir/name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:
                f.write(content)
        else:
            need((ROOT/name).read_bytes()==content,'guide file '+name)
    print('PASS guide: 12 recipients, 38 picture elements, 661 sources, 8 of 8 and 14 of 92')

if __name__=='__main__':
    main()

