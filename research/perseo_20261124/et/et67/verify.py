"""Verify without opening any private price archives."""
from tools67 import *
from scipy.optimize import minimize
from scipy.special import expit
def fits():
    f=prior('signals')
    lab=get('labels')
    joined=f.merge(lab,on=['mi','market','month','date','preference'],validate='one_to_one')
    assert len(joined)==246
    assert (joined.cutoff<joined.date).all() and (joined.known<joined.date).all()
    assert (joined.date<joined.event).all() and (joined.event<=joined.end).all()
    assert np.max(abs(joined[~joined.reset].NETTO-joined[~joined.reset].PIANO))<1e-10
    assert list(joined[~joined.common].month)==['2020-05','2020-06']
    p=get('predictions');assert len(p)==696
    assert ((p.joint>=375)&(p.p>.5)&(p.gain>0)).equals(p.active)
    d=get('decisions').set_index(['market','mi'])
    for mod in MODELS:
        q=p[p.model==mod].set_index(['market','mi'])
        assert q.active.sort_index().equals(d[mod].sort_index())
    ep=er=0.
    for i in range(24,82):
        cur=joined[joined.mi==i].set_index('market').loc[M]
        train=joined[(joined.mi<i-1)&(joined.end<cur.month.iloc[0]+'-01')&joined.common]
        assert len(train)==3*(i-1)-2
        w=1/(3*train.groupby('market').mi.transform('size').values)
        h=np.column_stack([(train.market==m).values for m in M]).astype(float)
        x=train[REL].values
        mean=np.average(x,axis=0,weights=w)
        sd=np.sqrt(np.average((x-mean)**2,axis=0,weights=w))
        X=np.c_[h,((x-mean)/sd).clip(-3,3)]
        Z=np.c_[np.eye(3),((cur[REL].values-mean)/sd).clip(-3,3)]
        pen=np.array([.1]*3+[1.]*len(REL))
        for k in MODELS:
            v=p[(p.mi==i)&(p.model==k)].set_index('market').loc[M]
            assert (v.n==len(train)).all() and (v.last_end==train.end.max()).all()
            r=train[k].values
            binary=np.where(abs(r)<=1.e-9,.5,(r>0).astype(float))
            def obj(b):
                a=X@b
                return (np.logaddexp(0,a)-a*binary)@w+.125*(b*b)@pen,X.T@(w*(expit(a)-binary))+.25*b*pen
            b=minimize(obj,np.zeros(len(pen)),method='BFGS',jac=True,tol=1.e-10)
            assert abs(b.jac).max()<2.e-8
            ep=max(ep,abs(expit(Z@b.x)-v.p).max())
            rms=np.array([np.sqrt((train[train.market==m][k]**2).mean()) for m in M])
            norm=(r/(h@rms)).clip(-3,3)
            A=np.vstack([X*np.sqrt(w[:,None]),np.diag(np.sqrt(pen))])
            B=np.r_[norm*np.sqrt(w),np.zeros(len(pen))]
            er=max(er,abs((Z@np.linalg.lstsq(A,B,rcond=None)[0])*rms-v.gain).max())
    print('Independent fits',ep,er)
    assert ep<1.e-7 and er<1.e-10
def accounts():
    z=get('accounts');a=get('episodes')
    assert len(z)==396 and len(a)==984 and get('cut_checks').max_error.max()<2e-6
    base=a.query("arm=='E14'").set_index(['market','mi'])
    e=a.join(base[['event_nav','end_nav','start_nav']],on=['market','mi'],rsuffix='_ref')
    assert (e.start_nav==e.start_nav_ref).all()
    assert abs(e.effect-100*(e.event_nav-e.event_nav_ref)/e.start_nav).max()<1.e-9
    assert abs(e.after-100*(e.end_nav-e.end_nav_ref)/e.start_nav).max()<1.e-9
    t=packed('paired_orders')
    assert abs(t.fee-1-.0015*abs(t.notional)).max()<1.e-7
    a=a.set_index(['market','mi','arm'])
    for tick in ['fees','total_fees']:
        f=t[t.pre_event] if tick=='fees' else t
        fees=f.groupby(['market','mi','arm']).fee.sum().reindex(a.index,fill_value=0)
        assert abs(fees-a[tick]).max()<1.e-7
    for m in M:
        nav=packed('nav_'+m)
        orders=packed('orders_'+m)
        assert 'price' not in orders.columns
        for r in z[z.market==m].itertuples():
            v=nav[(nav.rule==r.rule)&(nav.date>=r.start)].set_index('date')[r.scenario]
            assert v.index.is_monotonic_increasing and v.index.is_unique and v.index[-1]==r.end
            o=orders[(orders.rule==r.rule)&(orders.scenario==r.scenario)&(orders.date>=r.start)]
            assert len(o)==r.orders and abs(o.fee.sum()-r.fees)<1e-7
            impact=.003 if r.scenario in ['cost','joint'] else .0015
            assert np.max(abs(o.fee-1.-abs(o.notional)*impact))<1e-7
            assert abs((v/v.cummax()-1).min()-r.mdd)<1e-11
            assert abs((v.iloc[-1]/v.iloc[0])**(1/r.elapsed)-1-r.cagr)<1e-11
            assert abs((abs(o.notional)/v.loc[o.date].values).sum()/r.elapsed-r.turnover)<1e-8
    print(len(a),'paired paths',len(z),'summaries')
def secondary():
    s=get('sensitivity').set_index('code')
    assert len(s)==1053 and len(get('omissions'))==48
    for m in s.market.unique():
        dates=get('calendar_'+m).date
        k=np.where(dates>='2022-01-01')[0][0]
        years=(pd.Timestamp(dates.iloc[-1])-pd.Timestamp(dates.iloc[k])).days/365.2425
        trials=s[s.market==m]
        found=0
        for path in sorted(T.glob('checknav_'+m+'*.csv.gz')):
            frame=pd.read_csv(path,index_col='day')
            assert np.array_equal(frame.index,np.arange(len(dates)))
            found+=len(frame.columns)
            q=trials.loc[frame.columns]
            v=frame.iloc[k:]
            assert abs((v.iloc[-1]/v.iloc[0])**(1/years)-1-q.cagr).max()<1e-11
            assert abs((v/v.cummax()-1).min()-q.mdd).max()<1e-11
        assert found==len(trials)
        o=packed('checkorders_'+m)
        actual=o[o.day>=k].groupby('code').size()
        np.testing.assert_array_equal(actual.loc[trials.index],trials.orders)
        rate=np.where(o.code.str.endswith(('_cost','_joint')),.003,.0015)
        assert abs(o.fee-1-rate*abs(o.notional)).max()<1e-7
        print(m,'additional accounts',found,'orders',len(o))
if __name__=='__main__':
    fits();accounts();secondary()
    assert len(get('intervals'))==99
    print('All checks passed')
