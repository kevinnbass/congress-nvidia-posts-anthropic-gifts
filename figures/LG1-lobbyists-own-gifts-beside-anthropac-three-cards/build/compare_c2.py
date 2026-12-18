"""Sets the two like-for-like counts side by side. Run from the entry folder: python3 -I -B build/compare_c2.py"""
import csv
def rd(p): return list(csv.DictReader(open(p),delimiter='\t'))
A={}
for r in rd('record/c2_first_count.tsv'):
    if r['gifts_through']!='2026-06-30': continue
    c=r['company']
    if c in ('anthropic_study_table','anthropac_study_table') or 'study' in c: continue
    A[(c,r['measure'],'full' if r['cut'].startswith('full') else 'top87')]=r
B={(r['company'],r['measure'],'full' if r['cut']=='full' else 'top87'):r for r in rd('record/c2_recount.tsv')}
print('build companies',sorted({k[0] for k in A})); print('blind companies',sorted({k[0] for k in B}))
print('blind cuts',sorted({k[2] for k in B}),'build cuts',sorted({k[2] for k in A}))
import statistics
for meas in ('L_any','L_1000'):
    for cut in ('full','top87'):
        ka=[k for k in A if k[1]==meas and k[2]==cut]
        if not ka: print(meas,cut,'no build rows'); continue
        ra=sorted(ka,key=lambda k:-float(A[k]['gap_points'])); rank_a={k[0]:i+1 for i,k in enumerate(ra)}
        rows=[]
        for k in ka:
            kb=k if k in B else None
            if kb is None:
                alt=[x for x in B if x[1]==meas and x[2]==cut and (x[0]==k[0] or x[0].replace('_','')==k[0].replace('_','').replace('anthropac','anthropic'))]
                kb=alt[0] if alt else None
            if kb is None: print('no blind row for',k); continue
            a,b=A[k],B[kb]
            rows.append((k[0],int(a['pac_recipients']),int(b['recipients']),int(a['with_gift']),int(b['with_gift']),float(a['gap_points']),float(b['gap']),rank_a[k[0]],int(b['place'])))
        d=[abs(r[5]-r[6]) for r in rows]
        print(f'== {meas} {cut}: companies {len(rows)} | recipients equal {sum(r[1]==r[2] for r in rows)} | with_gift equal {sum(r[3]==r[4] for r in rows)} | gap diff mean {statistics.mean(d):.2f} max {max(d):.2f} | same place {sum(r[7]==r[8] for r in rows)}')
        for r in sorted(rows,key=lambda r:r[7]): print(f'   {r[0]:16s} build {r[3]}/{r[1]} gap {r[5]:6.2f} #{r[7]:<2d} | blind {r[4]}/{r[2]} gap {r[6]:6.2f} #{r[8]}')
