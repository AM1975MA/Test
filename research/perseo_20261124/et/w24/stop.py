"""W24. Freno su ET12 con stima limitata ai titoli di ogni metà. Da radice replica."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,multiprocessing as mp
assert __debug__
root=Path.cwd()
out=root/'W24/privato'
out.mkdir(exist_ok=True)
os.chdir('D2')
sys.path.insert(0,str(Path('et182').resolve()))
import prices as p,previsione as e
e.imposta('storico')
m=p.model
assert m is e.stima08
markets=['USA','EU','TR']
groups=['FULL']+[f'{i:02}{c}' for i in range(1,16) for c in 'AB']
def estimate(g):
    mask=np.ones(len(panel),bool) if g=='FULL' else panel[g].values
    local=panel.loc[mask]
    log=[];ts=[];skip=[]
    for month in hist.index:
        a=local[(local.mature<month)&(local['first']<month)]
        assert (a.date<a.mature).all() and (g=='FULL' or a[g].all())
        y=a.y_pre.to_numpy(int)
        n=a.date.nunique()
        rec=hist.loc[month]
        ok=n>=40 and len(np.unique(y))==3
        if ok:
            w=(1./a.groupby('date').date.transform('size')).to_numpy()
            mu,sd,b,prior=m.fit(a[m.PRE].to_numpy(float),y,w)
        else:
            skip.append(month)
            mu=np.zeros(len(m.PRE));sd=mu+1;b=np.zeros((len(mu)+1,3))
        if g=='FULL':
            assert len(a)==rec.n and n==rec.dates and ok
            ref=coef.loc[month].loc[['intercept']+m.PRE]
            for u,v in [(ref[m.CLASSES].values,b),(ref.center.values[1:],mu),(ref.scale.values[1:],sd)]:
                np.testing.assert_allclose(u,v,atol=1.e-10,rtol=0)
        if g!='FULL':
            other=g[:-1]+('A' if g[-1]=='B' else 'B')
            assert not a[other].any()
        for i,k in enumerate(['intercept']+m.PRE):
            ts.append((month,k,mu[i-1] if i else 0.,sd[i-1] if i else 1.,*b[i]))
        log.append([g,str(month.date()),len(a),int(rec.n-len(a)),n,str(a.mature.max().date()),str(a['first'].max().date()),int(not ok)])
    par=pd.DataFrame(ts,columns=['month','feature','center','scale',*m.CLASSES]).set_index(['month','feature'])
    par.to_csv(out/('coef_'+g+'.csv'),float_format='%.17g')
    values={}
    for area in markets:
        q=raw[area].copy()
        p.brake(q,par)
        for t in skip:q['dist'][pd.DatetimeIndex(q['dates']).to_period('M')==t.to_period('M')]=.055
        if g=='FULL':np.testing.assert_allclose(q['dist'],raw[area]['dist'],rtol=0,atol=1.e-12)
        assert np.isfinite(q['dist']).all() and .055<=q['dist'].min()<=q['dist'].max()<=.12
        values[area]=q['dist']
    np.savez_compressed(out/('dist_'+g+'.npz'),**values)
    print(g,len(skip),flush=True)
    return log
if __name__=='__main__':
    hist=pd.read_csv(root/'W09/storico_fit.csv',parse_dates=['month']).set_index('month')
    coef=pd.read_csv(root/'rebuild/senza/param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
    cat=pd.read_csv(root/'W17/privato/universo.csv',keep_default_na=False)
    panel=pd.concat([m.features(area,'main')[2] for area in markets],ignore_index=True)
    panel=panel[panel.y_pre.notna()].merge(cat[['market','ticker']+groups[1:]],how='left',on=['market','ticker'],validate='m:1')
    assert not panel[groups[1:]].isna().any().any()
    raw={}
    with np.load(root/'W19/privato/universi.npz') as u:
        for area in markets:
            with np.load(root/'rebuild/senza'/f'grid_{area}d2.npz') as f:
                raw[area]={k:f[k] for k in ['dates','calendar','tickers','bm','close','O','dist']}
            ids=cat[cat.market==area].set_index('ticker').loc[raw[area]['tickers'][:-2]]
            for g in groups[1:]:np.testing.assert_array_equal(ids[g].values,u[f'{g}_{area}_B'])
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        results=pool.map(estimate,groups,chunksize=1)
    df=pd.DataFrame(sum(results,[]),columns='gruppo mese n esclusi date maturazione ammissione ripiego'.split())
    assert len(df)==31*59 and (df.maturazione<df.mese).all() and (df.ammissione<df.mese).all()
    df.to_csv(out/'fit.csv',index=False)
    print(df.describe(),flush=True)
