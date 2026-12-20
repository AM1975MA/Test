"""Rilettura indipendente degli archivi dopo la simulazione e riconciliazione delle etichette."""
import numpy as np,pandas as pd
from infer import read,rd,save,D,M
from freeze import PARAM,K
from scipy.special import softmax
def verify():
    out=[];audit=[];events=[]
    P=read('plans');metric=read('accounts')
    for m in M:
        nav=rd(D/('nav_'+m+'.csv.gz'));orders=rd(D/('eseguiti_'+m+'.csv.gz'))
        months=rd(D/('mesi_'+m+'.csv.gz'))
        p=P[P.m==m]
        for (arm,sc),g in nav.groupby(['arm','scenario']):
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
            if arm not in ('F7','UNICA'):
                u=nav[(nav.arm=='UNICA')&(nav.scenario==sc)]
                for col in ['date','a','b','event']:assert np.array_equal(g[col],u[col])
                assert np.allclose((g.A+g.B).to_numpy(),(u.A+u.B).to_numpy(),atol=1.e-10,rtol=0,equal_nan=True)
                active=abs(g.A.to_numpy()-u.A.to_numpy())>1.e-10
                assert np.array_equal(active,g.action.ne(0))
                assert np.array_equal(g.set_index('date').action.reindex(j.date),j.action)
                assert np.array_equal(g.plan_date.notna(),active)
                assert np.array_equal(v.intervention,v.month.isin(g[active].date.str[:7]))
                plans=p[p[arm]!=0]
                assert np.array_equal(v.decision,v.month.isin(plans.date.str[:7]))
                assert set(g.plan_date.dropna()).issubset(set(plans.date))
                assert np.array_equal(g[active].plan_date.map(p.set_index('date')[arm]),g[active].action)
                for _,q in plans.iterrows():
                    use=g[g.plan_date.eq(q.date)]
                    ids=j[j.plan_date.eq(q.date)]
                    audit.append(dict(m=m,sc=sc,arm=arm,date=q.date,decision=q[arm],days=len(use),orders=len(ids),
                                start=use.date.min() if len(use) else '',end=use.date.max() if len(use) else ''))
            out.append(dict(m=m,arm=arm,sc=sc,days=len(g),fills=len(j),cash_error=err,fee_error=fe,
                        cagr_error=abs(ca-r.cagr),maxdd_error=abs(dd-r.maxdd)))
        ix=orders[orders.date.ge('2024-01-01')].copy()
        ix['side']=np.where(ix.notional>0,'BUY','SELL')
        events.append(ix[['market','arm','scenario','date','ticker','kind','side','action','plan_date']])
    assert len(out)==120
    b=pd.DataFrame(audit);s=b[(b.sc=='base')&(b.arm=='S')]
    assert len(s)==P.S.sum() and s.days.gt(0).sum()==13
    eff=read('effective')
    y=s.merge(eff[eff.arm=='S'],on=['m','arm','date'],validate='1:1')
    assert (y.days_x==y.days_y).all() and (y.orders==y.fills).all()
    save(pd.DataFrame(out),'check.csv');save(b,'flag_audit.csv')
    save(pd.concat(events,ignore_index=True),'events.csv.gz')
    print('Conti verificati',len(out),' · Piani S ed effettivi',len(s),s.days.gt(0).sum())
def forecast():
    c=read('coeff');pred=rd(D/'pred.csv.gz');x=rd(D/'features.csv.gz')
    p=x[x.avail].merge(pred[pred.avail][K+[z+k for z in PARAM for k in 'aro']],on=K,validate='1:1')
    tri=read('training');checks=[]
    for (m,cut),g in p.groupby(['market','cut']):
        st=tri[(tri.m==m)&(tri.cut==cut)].iloc[0]
        assert st['last']<cut and (g.used<=g.known).all() and (g.known<g.date).all()
        for model,fields in PARAM.items():
            coef=c[(c.m==m)&(c.cut==cut)&(c.model==model)].set_index('feature').loc[['constant']+fields]
            a=np.column_stack([np.ones(len(g)),g[fields].to_numpy()])
            y=softmax(((a-coef['mean'].to_numpy())/coef.sd.to_numpy())@coef[['acc','rev','rest']].to_numpy(),axis=1)
            delta=np.max(abs(y-g[[model+x for x in 'aro']].to_numpy()))
            assert delta<1.e-10
            checks.append(dict(m=m,cut=cut,model=model,n=len(g),max_delta=delta))
    assert len(checks)==108
    save(checks,'pred_check.csv')
if __name__=='__main__':verify();forecast()
