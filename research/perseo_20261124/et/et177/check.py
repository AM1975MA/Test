"""Audit indipendente sui file, sui quattro scenari e sui conti ereditati da ET176."""
from local import *
def verify():
    events=[];audit=[];reference=[];activity=[]
    met=join('account');actions=read('decisions').merge(read('extension')[K+['R']],on=K,validate='1:1')
    prior=rd('et176/accounts.csv')
    for arm in ['UNICA','F7','B']:
        x=met[met.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        y=prior[prior.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        pd.testing.assert_frame_equal(x,y,check_exact=True)
    for m in M:
        nav=rd(D/('nav_'+m+'.csv.gz'));orders=rd(D/('eseguiti_'+m+'.csv.gz'))
        months=rd(D/('mesi_'+m+'.csv.gz'))
        w=actions[actions.m==m]
        old=rd('et176/nav_'+m+'.csv.gz');fills=rd('et176/eseguiti_'+m+'.csv.gz')
        for (arm,sc),g in nav.groupby(['arm','scenario']):
            g=g.reset_index(drop=True)
            j=orders[(orders.arm==arm)&(orders.scenario==sc)]
            v=months[(months.arm==arm)&(months.scenario==sc)]
            r=met[(met.m==m)&(met.arm==arm)&(met.sc==sc)].iloc[0]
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

            assert np.array_equal(g.set_index('date').action.reindex(j.date),j.action)
            assert np.array_equal(v.intervention,v.month.isin(g[g.active].date.str[:7]))
            u=nav[(nav.arm=='UNICA')&(nav.scenario==sc)].reset_index(drop=True)
            assert np.allclose(g.multiplier.iloc[:-1],(g.before_cut*np.where(g.action==3,.5,1)).iloc[:-1])
            if arm in ('UNICA','F7','B'):
                rnav=old[(old.arm==arm)&(old.scenario==sc)].reset_index(drop=True)
                rf=fills[(fills.arm==arm)&(fills.scenario==sc)].reset_index(drop=True)
                assert len(g)==len(rnav) and len(j)==len(rf)
                for col in ['date','a','b','event','stops','reentries','n_held','rebalance']:
                    assert np.array_equal(g[col],rnav[col])
                for col in ['date','kind','ticker']:assert np.array_equal(j[col],rf[col])
                ec=np.nanmax(abs((g[['nav','cash_after']]-rnav[['nav','cash_after']]).values))
                ew=np.nanmax(abs((g[['A','B','multiplier']]-rnav[['A','B','multiplier']]).values))
                cols=['notional','quantity','fee','price']
                ef=np.nanmax(abs(j[cols].values-rf[cols].values))
                assert max(ec,ef)<1.e-7 and ew<1.e-10
                reference.append(dict(m=m,arm=arm,sc=sc,days=len(g),fills=len(j),cash=ec,weight=ew,orders=ef))
            if arm not in ('F7','UNICA'):
                for col in ['date','a','b','event']:assert np.array_equal(g[col],u[col])
                assert np.allclose(g.A,u.A*np.where(g.action==1,.5,1),rtol=0,atol=1.e-10,equal_nan=True)
                assert np.allclose(g.B,u.B*np.where(g.action==2,.5,1),rtol=0,atol=1.e-10,equal_nan=True)
                dates1=nav[(nav.arm=='UNICA')&(nav.scenario=='base')&nav.event.astype(bool)].date.to_numpy()
                lag=int(sc in ['lag','joint'])
                codes=np.zeros(len(g),int);dt=np.full(len(g),'',dtype='U10')
                fired=w[w[arm]!=0]
                for t in fired.itertuples():
                    i=g.date.searchsorted(t.date)
                    k=np.searchsorted(dates1,t.date,side='right')
                    end=g.date.searchsorted(dates1[k]) if k<len(dates1) else len(g)-1
                    if arm=='B':end=min(i+5,end)
                    sl=slice(i+lag,min(end+lag,len(g)-1))
                    assert not codes[sl].any()
                    codes[sl]=3 if arm=='B' else getattr(t,arm)
                    dt[sl]=t.date
                assert np.array_equal(g.action,codes) and np.array_equal(g.origin.fillna(''),dt)
                assert np.array_equal(v.decision,v.month.isin(fired.date.str[:7]))
                active=g[g.active]
                activity.append(dict(m=m,arm=arm,sc=sc,plans=fired.plan.nunique(),actions=len(fired),
                   enabled=active.origin.nunique(),days=g.action.ne(0).sum(),effective_days=len(active),
                   smaller=((g.exposure_after+1.e-7<u.exposure_after)&g.active).sum(),
                   affected=((g.exposure_after-u.exposure_after).abs()>1.e-7).sum()))
            audit.append(dict(m=m,arm=arm,sc=sc,err_cash=err,err_fee=fe,err_dd=abs(dd-r.maxdd),
                err_cagr=abs(ca-r.cagr),n=len(g),fills=len(j)))
            j=j.query("date>='2024-01-01'").copy()
            j['side']=np.where(j.notional>0,'BUY','SELL')
            events.append(j[['market','arm','scenario','date','ticker','kind','side','origin','action','active']])
    ev=pd.concat(events,ignore_index=True)
    assert len(audit)==108 and len(reference)==36 and len(ev)==met.orders.sum()
    save(audit,'checks.csv');save(reference,'parity176.csv');save(activity,'activity.csv');save(ev,'events.csv.gz')
    print(len(audit),'conti',len(ev),'eseguiti nel periodo',max(t['err_cash'] for t in audit),'scarto massimo cassa')
if __name__=='__main__':verify()
