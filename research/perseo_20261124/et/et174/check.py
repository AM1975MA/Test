"""Seconda lettura dei libri, senza richiamare il motore Q."""
import numpy as np,pandas as pd
from freeze import D,M,rd,save
from infer import read
def verify():
    out=[];compare=[]
    x=read('plans');y=read('balance_plan');z=read('pairs')
    for m in M:
        a=x[x.m==m];b=y[y.m==m]
        assert a.x22.equals(a.x21)
        calendar=rd('q172/inputs/Perseo_F29/results/signals.csv',usecols=['market','date'])
        d=calendar[(calendar.market==m)&(calendar.date>=a.date.min())&(calendar.date<'2026-11-02')].date
        extra=d[~d.isin(a.date)]
        compare.append(dict(m=m,n=len(a),risk=a.x22.sum(),change11=(a.x22!=a.x11).sum(),change21=(a.x22!=a.x21).sum(),
                    mean=b.conflict2.sum(),changeM1=(b.conflict2!=b.conflict1).sum(),extra=len(extra),
                    shortened=sum(a[a.date<t].x22.iloc[-1] for t in extra)))
        for pre in ('','f_'):
            nav=rd(D/(pre+'nav_'+m+'.csv.gz'));orders=rd(D/(pre+'eseguiti_'+m+'.csv.gz'))
            metric=read(pre+'accounts');ref=nav[(nav.arm=='UNICA')&(nav.scenario=='base')]
            for (arm,sc),g in nav.groupby(['arm','scenario']):
                j=orders[(orders.arm==arm)&(orders.scenario==sc)]
                r=metric[(metric.m==m)&(metric.arm==arm)&(metric.sc==sc)].iloc[0]
                dates=pd.to_datetime(g.date)
                assert dates.is_monotonic_increasing and dates.is_unique and g.date.iloc[-1]==r.end
                assert (j.date<r.end).all() and (g.n_held<=2).all() and (g.nav>0).all()
                rate=.003 if sc in ('cost','joint') else .0015
                fe=np.max(abs(j.fee-1-j.notional.abs()*rate))
                cash=10000-(j.notional+j.fee).groupby(j.date).sum().reindex(g.date,fill_value=0).cumsum()
                err=np.max(abs(cash.to_numpy()-g.cash_after.to_numpy()))
                assert err<1.e-7 and fe<1.e-8 and cash.min()>-1.e-7
                t=g[g.date>=r.start].nav.to_numpy()
                days=(pd.Timestamp(r.end)-pd.Timestamp(r.start)).days
                ca=(t[-1]/t[0])**(365.2425/days)-1;dd=min(t/np.maximum.accumulate(t)-1)
                assert abs(ca-r.cagr)<1.e-10 and abs(dd-r.maxdd)<1.e-10
                assert len(j[j.date>=r.start])==r.orders and abs(j[j.date>=r.start].fee.sum()-r.fees)<1.e-7
                if arm not in ('F7','UNICA'):
                    u=nav[(nav.arm=='UNICA')&(nav.scenario==sc)]
                    for col in ['date','a','b','event']:assert np.array_equal(g[col],u[col])
                    assert np.allclose((g.A+g.B).to_numpy(),(u.A+u.B).to_numpy(),atol=1.e-10,rtol=0,equal_nan=True)
                out.append(dict(set='F' if pre else 'D',m=m,arm=arm,sc=sc,days=len(g),fills=len(j),cash_error=err,fee_error=fe,
                                cagr_error=abs(ca-r.cagr),maxdd_error=abs(dd-r.maxdd)))
    assert len(out)==336
    common=pd.crosstab(z.loc[z.valid & z.conflict.eq(1),'month'],z.m).all(axis=1).sum()
    assert common==2
    save(pd.DataFrame(out),'check.csv');save(pd.DataFrame(compare),'audit.csv')
    print(pd.DataFrame(compare).to_string(index=False))
    print('Conti verificati',len(out),' · Mesi comuni con conflitto',common)
if __name__=='__main__':verify()
