"""Revisione ET22 indipendente. Eseguire python3 revisione.py /percorso/et21 [cartella_output]."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

K=['market','date','ticker']
G=K[:2]
BEGIN='2023-04-01'

def inputs(src):
    f=pd.read_csv(src/'variabili.csv.gz',float_precision='round_trip')
    assert (f.prior<f.date).all() and not f.duplicated(K).any()
    with np.load(src/'fasori.npz') as data:
        u=data['u']
        assert u.shape==(len(f),8)
        assert np.array_equal(np.isfinite(u).all(1),(data['w']>0).all(1))
    # Avvolgimento separato degli scarti angolari per evitare salti al taglio.
    wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
    a=wrap(np.diff(np.angle(u),axis=1))
    np.testing.assert_allclose(a[:,-1][f.angle.notna()],f.angle.dropna(),atol=1.e-12)
    speed=a/3
    avg=abs(speed.mean(1))
    motion=np.column_stack([avg,abs(speed[:,-1]),abs(wrap(a[:,-1]-a[:,-2]))/9,
                            speed.std(1),(speed**2).mean(1),avg*f.stability,
                            abs(wrap(a[:,-1]-a[:,:-1].mean(1)))])
    motion[~np.isfinite(u).all(1)]=np.nan
    f[[f'v{j}' for j in range(7)]]=motion
    z=pd.read_csv(src/'previsioni_alberi.csv.gz',float_precision='round_trip')
    assert ((z.latest<z.cut)&(z.cut<=z.date)).all()
    z=z[z.h.isin(['M','21']) & (z.position>0)].copy()
    assert z.groupby(G+['h']).position.agg(lambda p:sorted(p)==list(range(1,11))).all()
    assert (z.loc[z.valid,'end']>z.loc[z.valid,'date']).all()
    assert z.loc[z.valid,'ret'].notna().all()
    return z.merge(f.drop(columns=['slot','position']),on=K,validate='m:1',how='left')

def forecast(q,suffix):
    z=q.reset_index(drop=True).copy()
    p=z['Q'+suffix]
    r=z['r_Q'+suffix]
    assert p.between(0,1).all() and np.isfinite(r).all()
    z['up']=p>.5
    z['err']=z.up.ne(z.ret>0).where(z.valid,np.nan).astype(float)
    z['naive']=np.minimum(p,1-p)
    B=np.column_stack([p,abs(p-.5),z.up,r,abs(r),z.position,z.slot.notna(),
                       z.groupby(G).up.transform('mean'),z.market=='EU',z.market=='TR'])
    assert np.isfinite(B).all()
    agree=((z.D*z.trend>0)==z.up).where((z.D*z.trend).notna()).astype(float)
    x=np.column_stack([abs(z.r1),abs(z.r3),z.renergia,z.stability,z.persistence,z.quality,agree])
    v=z[[f'v{j}' for j in range(7)]].to_numpy()
    P=np.column_stack([B,x,np.isnan(x).any(1)])
    C=np.column_stack([P,v,np.isnan(v).any(1)])
    for cut,batch in z[z.date>=BEGIN].groupby('cut'):
        hist=z[z.valid & (z.end<cut)]
        n=hist.groupby('market').date.nunique()
        assert len(n)==3 and n.min()>=12 and hist.end.max()<cut<=batch.date.min()
        assert hist.date.max()<cut and hist.groupby(G).size().eq(10).all()
        w=(1/(30*hist.market.map(n))).to_numpy()
        np.testing.assert_allclose(w.sum(),1.)
        # Media e varianza ponderate calcolate sulle sole osservazioni presenti.
        for key,X in [('B',B),('P',P),('C',C)]:
            s=X[hist.index]
            denom=w@np.isfinite(s)
            mu=np.divide(w@np.nan_to_num(s),denom,out=np.zeros(s.shape[1]),where=denom>0)
            var=np.divide(w@np.nan_to_num((s-mu)**2),denom,out=np.zeros_like(mu),where=denom>0)
            W=np.nan_to_num((X-mu)/np.where(var>1.e-20,np.sqrt(var),1.)).clip(-4,4)
            fit=LogisticRegression(C=10,solver='lbfgs',max_iter=1000,tol=1.e-10)
            fit.fit(W[hist.index],hist.err,sample_weight=w)
            assert fit.n_iter_[0]<1000
            z.loc[batch.index,key]=fit.predict_proba(W[batch.index])[:,1]
    return z[z.date>=BEGIN].copy()

def review(src,dst):
    frame=inputs(src/'risultati')
    cal=pd.read_csv(src/'dati'/'mesi.csv')
    cal=cal[cal.month>=BEGIN[:7]].set_index('month')
    assert len(cal)==31
    rows=[]
    series={}
    detail=[]
    for seed,suffix in [(20261213,''),(11,'_11'),(37,'_37')]:
        for h,q in frame.groupby('h'):
            z=forecast(q,suffix)
            z['month']=z.date.str[:7]
            assert z[['B','P','C']].notna().all().all()
            d=z[z.month.isin(cal.index)].copy()
            assert d.valid.all() and len(d)==930
            for m,g in d.groupby('market'):
                g=g.sort_values(['date','position','ticker'])
                e=g.err
                stats=dict(seed=seed,h=h,market=m,n=len(g),errors=int(e.sum()))
                labels={}
                for name in ['naive','B','P','C']:
                    r=g.groupby('date')[name].rank(method='first',ascending=False)
                    labels[name]=r<=2
                    assert labels[name].sum()==62
                    stats['hits_'+name]=int(e[labels[name]].sum())
                    stats['brier_'+name]=float(((e-g[name])**2).mean())
                stats['swaps']=int((labels['C'] & ~labels['B']).sum())
                stats['changed_dates']=int(g.loc[labels['C'] & ~labels['B'],'date'].nunique())
                for a,b in [('C','B'),('P','B'),('C','P')]:
                    gain=((e-g[b])**2-(e-g[a])**2).groupby(g.month).mean().reindex(cal.index)
                    assert gain.notna().all()
                    stats[a+'_'+b]=gain.mean()
                    if seed==20261213:
                        series[h,m,a+'_'+b]=gain
                        if (a,b)==('C','B'):
                            stats['without_best']=gain.nsmallest(30).mean()
                            stats['separate']=gain[cal.nonoverlap].mean()
                            stats['first_adverse']=gain[ gain<0 ].index.min()
                rows.append(stats)
            if seed==20261213:
                detail.append(z[K+['h','B','P','C']])
    out=pd.DataFrame(rows)
    out.to_csv(dst/'revisione.csv',index=False)
    print(out.to_string(index=False))
    pd.concat(detail).to_csv(dst/'revisione_previsioni.csv',index=False)
    # Contrasti sincronizzati sulle stesse origini, famiglia completa di 18 confronti.
    t=pd.DataFrame(series)
    assert t.shape==(31,18)
    rng=np.random.default_rng(20261214)
    grid=(rng.integers(31,size=(12000,6,1))+np.arange(6))%31
    u=t.to_numpy()[grid.reshape(12000,-1)[:,:31]].mean(axis=1)
    sd=u.std(axis=0,ddof=1)
    q=np.quantile((abs(u-t.mean().to_numpy())/sd).max(axis=1),.95)
    bands=pd.DataFrame(dict(diff=t.mean(),lower=t.mean()-q*sd,upper=t.mean()+q*sd))
    bands.index.names=['h','market','contrast']
    print(bands)
    bands.to_csv(dst/'revisione_bande.csv')

if __name__=='__main__':
    dst=Path(sys.argv[2] if len(sys.argv)>2 else '.')
    dst.mkdir(parents=True,exist_ok=True)
    review(Path(sys.argv[1]),dst)
