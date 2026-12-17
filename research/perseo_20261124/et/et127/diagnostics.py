"""Exploratory ex-post risk normalization. No refit or candidate selection."""
from sim import *
import itertools
def check():
    a=rd(out/'all.csv')
    data=[];coverage=[]
    for m in M:
        nav=pd.concat([rd(k) for k in sorted(out.glob('nav_'+m+'*.gz'))])
        v=nav.set_index('date').loc['2022':]
        assert v.index.is_unique and v.index.is_monotonic_increasing
        rr=v.pct_change().iloc[1:]
        yrs=(pd.Timestamp(v.index[-1])-pd.Timestamp(v.index[0])).days/365.2425
        for row in a[(a.market==m)&(a.key.str.endswith('_base'))].itertuples():
            r=rr[row.key];u=rr.UNICA_on_base
            assert np.isclose(r.std()*np.sqrt(252)*100,row.vol)
            target=min(r.std(),u.std())
            def calc(x):
                f=target/x.std()
                h=np.log1p(x*f)
                c=np.r_[1,np.exp(h.cumsum())]
                return f,100*np.expm1(h.sum()/yrs),100*(c/np.maximum.accumulate(c)-1).min(),h
            f,c,d,x=calc(r);fu,cu,du,y=calc(u)
            delta=(x-y).groupby(x.index.str[:7]).sum()
            data.append(dict(market=m,key=row.key,scale=f,scale_unica=fu,vol=target*np.sqrt(252)*100,cagr=c,cagr_u=cu,dd=d,dd_u=du,
                     delta=c-cu,minus3_log_pct=delta.nsmallest(55).sum()*100))
        e=rd(out/'effects.csv').query('market==@m')
        for s in ['O','P','S']:
            v=e[e.selector==s]
            coverage.append(dict(market=m,selector=s,positive=(v.delta_cagr>0).sum(),n=len(v),minimum=v.delta_cagr.min(),maximum=v.delta_cagr.max()))
    write(pd.DataFrame(data),'matched');write(pd.DataFrame(coverage),'directions')
if __name__=='__main__':check()
