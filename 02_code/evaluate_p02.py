"""Summarize P02 (Python 3.10+, standard library only).
Use after locking B*/M* in protocol and running P01/analyze.py on P02 files.
python evaluate_p02.py P02/trials.csv P02/results.csv P02/run_metadata.csv peak100 energy5 P02/summary.csv
Replace peak100 and energy5 with the methods locked at G2. This checks IDs,
labels and complete planned rows, not the physical acquisition or protocol approval.
"""
import csv, sys
from collections import Counter
from pathlib import Path
ZONES=('A','M','B'); LOADS=('empty','balanced','asymmetric')
BASE=('peak100','energy100'); NEW=('energy5','energy20')
def read(path):
    with open(path, encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def unique(rows):
    ids=[r['trial_id'] for r in rows]
    if len(set(ids))!=len(ids) or not all(ids): raise ValueError('Duplicate/empty trial_id')
    return {r['trial_id']:r for r in rows}
def summarize(plan, results, metadata, baseline, candidate):
    if baseline not in BASE or candidate not in NEW: raise ValueError('Use locked long and short method names')
    p=unique(plan); q=unique(results); m=unique(metadata)
    if any(r['split'] not in ('cal','test') or r['zone'] not in ZONES or r['status'] not in ('OK','FAIL') for r in p.values()): raise ValueError('Unfinished or invalid schedule')
    if any(r['status']=='FAIL' and not r['note'].strip() for r in p.values()): raise ValueError('Missing failure reason')
    t={i:r for i,r in p.items() if r['split']=='test'}
    if not t or set(t)!=set(q) or set(p)!=set(m): raise ValueError('Incomplete or extra test/metadata IDs')
    for i,r in t.items():
        if r['load'] not in LOADS or not m[i]['block_id'].strip(): raise ValueError('Missing load/block '+i)
        if any(r[k]!=q[i][k] for k in ('split','load','zone','point','energy')): raise ValueError('Inconsistent label '+i)
        if q[i]['valid'] not in ('0','1') or (r['status']=='FAIL' and q[i]['valid']=='1'): raise ValueError('Inconsistent validity '+i)
        if q[i]['valid']=='1' and any(q[i][a+'_pred'] not in ZONES for a in (baseline,candidate)): raise ValueError('Invalid prediction '+i)
    def pred(r,method): return r[method+'_pred'] if r['valid']=='1' else 'FAIL'
    groups=[('all','all',list(t))]
    for load in LOADS:
        ids=[i for i,r in t.items() if r['load']==load]
        if not ids: raise ValueError('Missing load '+load)
        groups.append((load,'all',ids))
        for block in sorted({m[i]['block_id'] for i in ids}): groups.append((load,block,[i for i in ids if m[i]['block_id']==block]))
    out=[]
    for load,block,ids in groups:
        n=len(ids); counts=Counter((pred(q[i],baseline)==t[i]['zone'],pred(q[i],candidate)==t[i]['zone']) for i in ids)
        for method in (baseline,candidate):
            cm=Counter((t[i]['zone'],pred(q[i],method)) for i in ids)
            f1=[]
            for z in ZONES:
                tp=cm[z,z];fp=sum(cm[x,z] for x in ZONES if x!=z);fn=sum(cm[z,x] for x in (*ZONES,'FAIL') if x!=z)
                f1.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
            correct=sum(cm[z,z] for z in ZONES)
            row=dict(load=load,block_id=block,method=method,n=n,valid=sum(q[i]['valid']=='1' for i in ids),correct=correct,accuracy=correct/n,macro_f1=sum(f1)/3,candidate_only=counts[False,True],baseline_only=counts[True,False],both_correct=counts[True,True],both_wrong=counts[False,False],delta_pp=100*(counts[False,True]-counts[True,False])/n)
            row.update({z+'_'+a:cm[z,a] for z in ZONES for a in (*ZONES,'FAIL')});out.append(row)
    return out

def self_test():
    p=[];q=[];m=[]
    for j,load in enumerate(LOADS):
        for k,z in enumerate(ZONES):
            i=f'T{j}{k}';r=dict(trial_id=i,split='test',load=load,zone=z,point='P1',energy='low',status='FAIL' if k==2 else 'OK',note='test failure' if k==2 else '')
            p.append(r);m.append(dict(trial_id=i,block_id='B01'));q.append(dict(r,valid='0' if k==2 else '1',peak100_pred=z if k==0 else 'B',energy5_pred=z))
    out=summarize(p,q,m,'peak100','energy5');assert out[0]['correct']==3 and out[1]['correct']==6 and out[0]['n']==9
    try: summarize(p,q[:-1],m,'peak100','energy5')
    except ValueError: pass
    else: raise AssertionError('Missing test accepted')
    print('PASS: paired counts, FAIL, missing ID rejection (synthetic only)')
if __name__=='__main__':
    if sys.argv[1:]==['--self-test']: self_test()
    elif len(sys.argv)==7:
        rows=summarize(*map(read,sys.argv[1:4]),*sys.argv[4:6]);out=Path(sys.argv[6]);out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        print('Wrote',out,'; compare against locked schedule and manual QC')
    else: raise SystemExit(__doc__)
