"""Rilettura degli archivi, cassa, decisioni e interazioni."""
import numpy as np,pandas as pd
from infer import read,rd,save,D,M
def verify():
    out=[];audit=[];events=[]
    P=read('plans');metric=read('accounts');W=read('signals')
    assert (P.trained_through<P.cut).all() and (P.nav_date<=P.known).all() and (P.used<=P.known).all() and (P.known<P.date).all()
    assert ((P.pred>P.hurdle).astype(int)-(P.pred< -P.hurdle).astype(int)).equals(P.A)
    assert (W.used<=W.known).all() and (W.known<W.date).all() and (W.days.between(1,5)).all()
    assert (W.weak_a&W.weak_b&W.available).astype(int).equals(W.B)
    for m in M:
        nav=rd(D/('nav_'+m+'.csv.gz'));orders=rd(D/('eseguiti_'+m+'.csv.gz'))
        months=rd(D/('mesi_'+m+'.csv.gz'))
        p=P[P.m==m];w=W[W.m==m]
        starts=nav[(nav.arm=='UNICA')&(nav.scenario=='base')&nav.event.astype(bool)].date.tolist()
        assert set(p.date).issubset(set(starts))
        for (arm,sc),g in nav.groupby(['arm','scenario']):
            g=g.reset_index(drop=True)
            j=orders[(orders.arm==arm)&(orders.scenario==sc)]
            v=months[(months.arm==arm)&(months.scenario==sc)]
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

            assert np.max(abs(np.diff(np.log(g[g.date>='2022-01-01'].drop_duplicates(subset='date').set_index('date').nav.reindex(list(v.opening)+[r.end])))-v.log))<1.e-10
            assert np.allclose(g.multiplier.iloc[:-1],(g.before_cut*np.where(g.B_cut,.5,1)).iloc[:-1])
            assert np.array_equal(g.action,3*g.B_cut.astype(int)+g.A_direction)
            assert np.array_equal(g.set_index('date').action.reindex(j.date),j.action)
            assert np.array_equal(v.intervention,v.month.isin(g[g.action!=0].date.str[:7]))
            u=nav[(nav.arm=='UNICA')&(nav.scenario==sc)].reset_index(drop=True)
            lag=int(sc in ['lag','joint'])
            expect=np.zeros(len(g),bool);daysA=daysB=both=0
            if arm in ('B','AB'):
                for a in w[w.B==1].itertuples():
                    i,k=g.date.searchsorted([a.date,a.end]);assert k-i==a.days
                    expect[i+lag:min(k+lag,len(g)-1)]=True
            assert np.array_equal(g.B_cut,expect)
            if arm in ('A','B','AB'):
                for col in ['date','a','b','event']:assert np.array_equal(g[col],u[col])
                assert np.allclose((g.A+g.B).to_numpy(),(u.A+u.B).to_numpy(),atol=1.e-10,rtol=0,equal_nan=True)
                active=(g.A-u.A).abs()>1.e-10
                assert np.array_equal(active,g.A_direction.ne(0))
                decisions=set()
                if arm in ('A','AB'):decisions.update(p[p.A!=0].date)
                if arm in ('B','AB'):decisions.update(w[w.B!=0].date)
                assert np.array_equal(v.decision,v.month.isin({x[:7] for x in decisions}))
                origin=pd.Series(starts,index=starts).reindex(g.date,method='ffill').shift(lag).reset_index(drop=True)
                aa=p.set_index('date')
                on=(u.A>1.e-10)&(u.B>1.e-10)&origin.isin(aa.index)
                expected=np.where(on,origin.map(aa.A).fillna(0),0) if arm!='B' else np.zeros(len(g))
                assert np.array_equal(g.A_direction,expected)
                target=u.A+expected*(u.A+u.B)*np.where(u.A>u.B,-.1,.1)
                assert np.allclose(g.A,target,rtol=0,atol=1.e-10,equal_nan=True)
                daysA=active.sum();daysB=g.B_cut.sum();both=(active&g.B_cut).sum()
                if sc=='base':
                    audit.append(dict(m=m,arm=arm,A_dates=origin[active].nunique(),A_days=daysA,B_days=daysB,
                       both=both,B_invested=(g.B_cut&g.before_cut.gt(0)&(g.A+g.B).gt(0)).sum(),
                       B_smaller=(g.B_cut&(g.exposure_after+1.e-7<u.exposure_after)).sum()))
            out.append(dict(m=m,arm=arm,sc=sc,err_cash=err,err_fee=fe,err_dd=abs(dd-r.maxdd),
                err_cagr=abs(ca-r.cagr),n=len(g),fills=len(j),A=daysA,B=daysB,both=both))
            j=j.query("date>='2024-01-01'").copy()
            j['side']=np.where(j.notional>0,'BUY','SELL')
            events.append(j[['market','arm','scenario','date','ticker','kind','side','A_direction','B_cut']])
    ev=pd.concat(events,ignore_index=True)
    assert len(out)==60 and len(ev)==metric.orders.sum()
    save(out,'checks.csv');save(audit,'activity.csv');save(ev,'events.csv.gz')
    print(len(out),'conti',len(ev),'eseguiti nello studio',max(t['err_cash'] for t in out),'scarto massimo cassa')
if __name__=='__main__':verify()
