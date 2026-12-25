"""From the private ET206 workspace, export only the inputs for LEAN, then run the original accounts."""
from pathlib import Path
import sys, csv
import numpy as np
import pandas as pd
sys.path.insert(0,'gap206')
import base as b
D=Path('Data/et206')
R=Path('results206/py')
for folder in [D,R,Path('results206/lean'),Path('results206/logs')]:
    folder.mkdir(exist_ok=True,parents=True)
dates=b.dates.strftime('%Y-%m-%d')
s=b.signals
ids=np.unique(np.r_[s['U0'],s['D0']])
ids=ids[ids<b.c]
print(len(ids),len(dates),b.brake.shape)
# Export all days for each possible security. The clock comes from the same subscriptions.
for j in ids:
    cols=[dates,np.full(b.n,j),b.hist[:,j],b.div[:,j],b.brake[:,j],b.q['gap'][:,j]]
    for book in b.books:
        q=book._buffers[0][:,j]
        cols.extend([q['open'],q['low'],q['pc'],q['observed'],book._buffers[2][:,j]])
    with (D/(b.names[j]+'.csv')).open('w') as f:csv.writer(f).writerows(zip(*cols))
(D/'isin.txt').write_text(''.join(f'{b.names[j]}\n' for j in ids))
for label in ['U','D','PARI','F7','E14','E0013','E0414']:
    a=s[label+'0']
    w=s[label+'1']
    cols=[dates,a[:,0],a[:,1],w[:,0],w[:,1],s[label+'2'],s[label+'3'],b.schedule,b.q['g'],b.q['ud1'],b.q['uneg'],b.q['cooldown_rule'],b.q['recovery'].astype(int)]
    with (D/(label+'.txt')).open('w') as f:csv.writer(f).writerows(zip(*cols))
ref=pd.read_csv('gap206/scenari.csv').query('paniere==0').set_index(['modello','mask'])
rows=[]
primary=['U-A','UNICA','X']
models=pd.read_csv('out/conti.csv').query("area=='P' and ramo=='C' and scenario=='base' and paniere==0").modello.tolist()
assert len(set(models))==len(models)==22
for model in primary+[x for x in models if x not in primary]:
    engine=model
    if model not in primary:
        # Reuse the same C++ interface with the other archived schedules.
        prefix='U' if model=='UO' else model.split('-')[0]
        for i,k in enumerate(['ids','w','mode']):
            b.plans[k][90,4]=s[prefix+str(i)]
        b.plans['alert'][90,1]=s[prefix+'3'] if model.endswith('O') else 0
        b.brake=np.load('tmp12/C/dist_TR.npy') if '-A' in model else b.fixed
        if model=='PARI':
            assert model==models[-1]
            b.brake=np.ones_like(b.fixed)
            b.q['g'][:]=1.
            b.plans['mode'][90,4]=1
            # ET206 comparator: no shock, force rebalance on each scheduled date.
            original=b.fn
            def pari(*a):
                a=list(a)
                a[11]=0
                a[-1]=1
                return original(*a)
            b.fn=pari
        engine='X'
    scenarios=[(m,'std',{}) for m in (range(-1,16) if model in primary else [-1,3,15])]
    if model=='U-A':
        scenarios.extend((m,k,{k:0.}) for m in [-1,3,15] for k in ['ticket','impact','slip'])
        scenarios.extend((m,'free',dict(ticket=0.,impact=0.,slip=0.)) for m in [-1,3,15])
    for m,attr,opts in scenarios:
        tag=f'{model}_{m}_{attr}'
        x,nav,f,_,_,cash=b.sim(m,model=engine,**opts)
        x["modello"]=model
        if attr=='std':
            for key in (['finale','cagr','calo','costi','ordini','stop','dividendi'] if model in primary else []):
                assert abs(x[key]-ref.loc[(model,m),key])<1e-6,(tag,key)
            if m in [-1,15]:
                z=np.load(f"priv/{'TR' if m==-1 else 'P'}_C_{model}_base.npz")
                np.testing.assert_allclose(nav,z['nav'],rtol=0,atol=1.e-7)
                assert np.array_equal(f,z['ordini'])
        rows.append(dict(tag=tag,attr=attr,**x))
        pd.DataFrame(dict(date=dates,nav=nav,cash=cash)).to_csv(R/(tag+'.csv'),index=False)
        df=pd.DataFrame(f)
        df['isin']=b.names[f['id']]
        df.to_csv(R/(tag+'.fills'),index=False)
pd.DataFrame(rows).to_csv('results206/python.csv',index=False)
print('Python OK',len(rows))
