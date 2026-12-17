"""Offline pilot analysis; Python 3.10+, standard library only.
Usage: python analyze.py trials.csv signals results.csv
Run python analyze.py --self-test for a numerical feature check (not research evidence).
"""
import csv, math, statistics as st, sys
from pathlib import Path
ZONES=('A','M','B')
METHODS=('peak100','energy100','energy5','energy20')
def features(t,a,b):
    pre=[i for i,x in enumerate(t) if -20<=x<0]
    if len(pre)<20: raise ValueError('Insufficient pre-trigger samples')
    if any(y<=x for x,y in zip(t,t[1:])): raise ValueError('Non-increasing time')
    dt=st.median(y-x for x,y in zip(t,t[1:]))
    if dt>0.126 or any(abs(y-x-dt)>dt*.1 for x,y in zip(t,t[1:])): raise ValueError('Need regular >=8 kHz paired samples')
    if t[0]>-19.8 or t[-1]<99.8: raise ValueError('Need -20 to 100 ms record')
    if not all(math.isfinite(v) for v in t+a+b): raise ValueError('Nonfinite signal')
    a0=st.mean(a[i] for i in pre); a=[x-a0 for x in a]
    b0=st.mean(b[i] for i in pre); b=[x-b0 for x in b]
    def get(end,peak):
        ii=[i for i,x in enumerate(t) if 0<=x<end]
        if not ii: raise ValueError('Empty feature window')
        if peak: x,y=max(abs(a[i]) for i in ii),max(abs(b[i]) for i in ii)
        else: x,y=math.sqrt(st.mean(a[i]**2 for i in ii)),math.sqrt(st.mean(b[i]**2 for i in ii))
        if max(x,y)<=1e-12: raise ValueError('No response')
        return math.log((x+1e-12)/(y+1e-12))
    return {'peak100':get(100,True),'energy100':get(100,False),'energy5':get(5,False),'energy20':get(20,False)}
def main(meta,folder,out):
    rows=list(csv.DictReader(open(meta,encoding='utf-8-sig'))); ids=set(); good=[]; invalid=[]
    for r in rows:
        tid=r['trial_id'];
        if tid in ids: raise ValueError('Duplicate trial '+tid)
        ids.add(tid)
        if r['zone'] not in ZONES or r['split'] not in ('cal','test'): raise ValueError('Bad label/split '+tid)
        try:
            if r['status']!='OK': raise ValueError('record status '+r['status'])
            with open(Path(folder)/(tid+'.csv'),encoding='utf-8-sig') as f:
                v=[(float(q['t_ms']),float(q['s1']),float(q['s2'])) for q in csv.DictReader(f)]
            t,a,b=map(list,zip(*v)); good.append((r,features(t,a,b)))
        except (OSError,ValueError,KeyError) as e: invalid.append((r,str(e)))
    centers={m:{z:st.median([f[m] for r,f in good if r['split']=='cal' and r['zone']==z]) for z in ZONES} for m in METHODS}
    fields=['trial_id','split','load','zone','point','energy','valid','reason']+list(METHODS)+[m+'_pred' for m in METHODS]
    with open(out,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r,x in good:
            if r['split']=='test': w.writerow({**{k:r[k] for k in fields[:6]},'valid':1,**x,**{m+'_pred':min(ZONES,key=lambda z:abs(x[m]-centers[m][z])) for m in METHODS}})
        for r,e in invalid:
            if r['split']=='test': w.writerow({**{k:r[k] for k in fields[:6]},'valid':0,'reason':e})
    print('Calibration valid:',sum(r['split']=='cal' for r,f in good),'invalid:',sum(r['split']=='cal' for r,e in invalid)); print('Centroids',centers)
    test=list(csv.DictReader(open(out,encoding='utf-8')))
    for load in sorted({r['load'] for r in test}):
        subset=[r for r in test if r['load']==load]
        for m in METHODS:
            n=sum(r.get(m+'_pred')==r['zone'] for r in subset); print(load,m,n,'/',len(subset))
    print('Invalid events count as failures; no tuning on test.')
if __name__=='__main__':
    if sys.argv[1:]==['--self-test']:
        t=[i/8 for i in range(-160,801)];a=[0 if x<0 else 2 for x in t];b=[0 if x<0 else 1 for x in t]
        assert all(abs(x-math.log(2))<1e-9 for x in features(t,a,b).values()); print('PASS feature self-test (synthetic unit test only)')
    elif len(sys.argv)==4: main(*sys.argv[1:])
    else: raise SystemExit(__doc__)
