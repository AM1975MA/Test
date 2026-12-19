"""Independent accounting and pair readback from archived rows, positions and costs."""
from pathlib import Path
import pandas as pd,numpy as np,sys,json
from math import fsum
D=Path('et173')
def read(name):return pd.read_csv(D/name,float_precision='round_trip')
out=[]
for m in ('USA','EU','TR'):
    for series in ['','weight_']:
        nav=read(series+'nav_'+m+'.csv.gz');f=read((series+'fills_' if series else 'eseguiti_')+m+'.csv.gz')
        metric=read('weight_paths.csv' if series else 'accounts.csv')
        if series:metric=metric[metric.period==58]
        check=read((series+'check_' if series else 'riconciliazione_')+m+'.csv.gz')
        assert check[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
        assert check.max_positions.max()<=2 and check.min_cash.min()>-1.e-7
        for (arm,sc),g in nav.groupby(['arm','scenario']):
            j=f[(f.arm==arm)&(f.scenario==sc)]
            r=metric[(metric.m==m)&(metric.arm==arm)&(metric.sc==sc)].iloc[0]
            dates=pd.to_datetime(g.date);assert dates.is_monotonic_increasing and dates.is_unique
            assert np.allclose(j.fee,1+abs(j.notional)*(.003 if sc in ('cost','joint') else .0015),rtol=0,atol=1.e-8)
            cash=10000-(j.notional+j.fee).groupby(j.date).sum().reindex(g.date,fill_value=0).cumsum()
            err=np.max(abs(cash.to_numpy()-g.cash_after.to_numpy()))
            assert err<1.e-7
            t=g[g.date>=r.start].nav.to_numpy()
            d=(pd.Timestamp(r.end)-pd.Timestamp(r.start)).days
            ca=(t[-1]/t[0])**(365.2425/d)-1;dd=min(t/np.maximum.accumulate(t)-1)
            assert abs(ca-r.cagr)<1.e-10 and abs(dd-r.maxdd)<1.e-10
            assert len(j[j.date>=r.start])==r.orders and not (j.date==r.end).any()
            out.append(dict(set='F' if series else 'C',m=m,arm=arm,sc=sc,days=len(g),fills=len(j),cash_error=err,
                            cagr_error=abs(ca-r.cagr),maxdd_error=abs(dd-r.maxdd)))
    f=read('features.csv.gz');f=f[f.market==m]
    pp=read('pairs.csv.gz');pp=pp[pp.m==m]
    a=np.load(f'et172/{m}20.npy',mmap_mode='r')
    starts=np.r_[0,np.flatnonzero(np.diff(a[:,0]))+1]
    choices=read('choices.csv');choices=choices[choices.m==m]
    ranking=read('ranking_month.csv');ranking=ranking[ranking.m==m].set_index('j')
    for p in choices.itertuples():
        index=p.j;g=f[f.j==index].reset_index(drop=True)
        assert np.all(g.lag_date<g.date)
        z=a[starts[index-24]:starts[index-24]+len(g)]
        assert np.array_equal(g.idx,z[:,2]) and np.allclose(g.R,z[:,11])
        sub=pp[pp.j==index];u=sub.x.values;v=sub.y.values
        assert not sub.duplicated(['x','y']).any() and np.all(u<v)
        def delta(name):return g[name].values[u]-g[name].values[v]
        assert np.all(delta('family_id')!=0) and np.all(delta('group')==0)
        assert abs(delta('bm')).max()<=.25 and abs(delta('bg')).max()<=.35
        assert abs(np.log(g.sig.values[u]/g.sig.values[v])).max()<=np.log(1.25)
        assert np.all(g.rep.values[u]&g.rep.values[v]&g.valid.values[u]&g.valid.values[v])
        T=(z[u,8]-z[v,8])*delta('R')
        assert np.isfinite(T).sum()==ranking.loc[index,'scored']
        assert abs((np.sum(T>0)+.5*np.sum(T==0))/np.isfinite(T).sum()-ranking.loc[index,'R'])<1.e-12
    clock=read('clock_'+m+'.csv')
    assert (clock.latest_training_end<clock.date).all() and (clock.latest_price<clock.date).all()
    assert clock.max_error.max()<1.e-9 and clock.predictions.sum()==len(f)
ci=read('intervals.csv');wf=read('weight_intervals.csv')
for a in [ci,wf]:assert (a.lo<0).all() and (a.hi>0).all()
assert len(out)==120
s=pd.DataFrame(out);s.to_csv(D/'check.csv',index=False)
p=read('parity.csv')
assert p[['err_weight','err_fill','err_nav_cash']].max().max()<1.e-7
print('OK',s.groupby('set').agg(paths=('m','size'),days=('days','sum'),fills=('fills','sum'),worst_cash=('cash_error','max'),worst_cagr=('cagr_error','max')))
print('Controls',len(p),p.dates.sum(),p.fills.sum(),'max error',p.err_nav_cash.max())
