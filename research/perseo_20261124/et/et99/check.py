"""Internal cross-checks. Rebuild corrections from realized cohorts and saved original probabilities."""
from estimate import *
def main():
    a=read('accounts')
    old83=previous('et83/out/accounts')
    p=read('scored_held')
    v=pd.concat([p,unpack('alternatives').merge(unpack('labels_alt'),on=ID,validate='1:1')],ignore_index=True)
    params=read('params');assert len(params)==120
    ver=[]
    for role in ROLES:
        for m in M:
            f=v[(v.market==m)&(v.role==role)].copy()
            mxdiff=0.
            for c in sorted(f.cut.unique()):
                past=f[f.scored&f.end.lt(c)]
                sub=f[f.cut==c]
                assert (past.date<c).all() and (sub.date>=c).all()
                b=past.groupby('date')[['up','down','raw_up','raw_down']].mean()
                q=params.query('role==@role and market==@m and cut==@c').iloc[0]
                assert len(b)==q.n and q['last']<c
                r=np.ones(3)
                if len(b):
                    u,d,x,y=b.mean()
                    r=(12+len(b)*np.array([u/x,(1-u-d)/(1-x-y),d/y]))/(12+len(b))
                np.testing.assert_allclose(r,[q.factor_up,q.factor_mid,q.factor_down],atol=1.e-12,rtol=0.)
                b0=sub[['raw_up','raw_mid','raw_down']].to_numpy()*r
                b1=b0/b0.sum(1,keepdims=True)
                b2=sub[['cal_up','cal_mid','cal_down']].to_numpy()
                mxdiff=max(mxdiff,np.nanmax(abs(b1-b2)))
                assert np.allclose(b1,b2,rtol=0.,atol=1.e-12,equal_nan=True)
            ver.append(dict(role=role,market=m,n=len(f),max_error=mxdiff))
    write(ver,'audit')
    e=read('proposals')
    pp=e[e.valid]
    for h in MOD:
        assert (e[h+'_go']==e[h+'_net'].gt(1e-12)).all()
        assert np.allclose(e[h+'_net'],(e['alt_'+h+'_mean']-e['held_'+h+'_mean'])*e.weight-e.cost)
        assert np.allclose(pp[h+'_regret'],np.where(pp[h+'_go'],np.maximum(-pp.net,0),np.maximum(pp.net,0)))
    assert np.allclose(pp.net,pp.real_acquired+pp.real_avoided-pp.real_sacrificed-pp.real_assumed-pp.cost)
    assert np.allclose(pp.net,(pp.alt_ret-pp.held_ret)*pp.weight-pp.cost)
    assert len(a)==74 and a.err.max()<1e-7
    z0=read('controls')
    assert len(z0)==24 and z0.nav_error.max()<2e-6
    recap=[];totals=[]
    for m in M:
        nv=unpack('nav_'+m)
        ac=unpack('actions_'+m)
        orders=unpack('orders_'+m)
        for k in a[a.market==m].itertuples():
            nav=nv[k.key];trade=orders[orders.key==k.key]
            assert abs(nav.iat[-1]-k.final)<1e-7 and (nav>0).all()
            assert len(trade[trade.date>='2022-01-01'])==k.orders
            if k.rule in ['cal','gate','raw','freq']:
                d=ac[ac.key==k.key]
                assert len(d)==58 and (d.action>0).sum()==k.decisions
                if k.rule!='gate' and k.decisions==0:
                    assert max(abs(nav-nv['UNICA_'+k.scenario]))<1e-7
                if k.rule=='cal' and k.decisions:
                    for day in d[d.action>0].itertuples():
                        assert e.query('date==@day.date and market==@m').cal_go.item()
        for sample,f in [('main',pp[(pp.market==m)&pp.gate]),('all_ready',pp[(pp.market==m)&pp.ready])]:
            recap.append(dict(market=m,sample=sample,n=len(f),wins=(f.net>0).sum(),pre_cost=(f.cal_gross>1e-12).sum(),
                    forecast=f.cal_net.mean(),real=f.net.mean(),cost=f.cost.mean(),best_gross=f.cal_gross.max(),
                    best_net=f.cal_net.max(),frequency=f.freq_net.mean(),n_accepted=f.cal_go.sum(),
                    n_raw=f.raw_go.sum(),n_freq=f.freq_go.sum(),raw_mean=f.raw_net.mean(),cal_net=f.cal_pay.sum(),raw_net=f.raw_pay.sum()))
            cols=['sacrificed','real_sacrificed','sacrificed_tail','real_tail','acquired','real_acquired','assumed','real_assumed','avoided','real_avoided','cost','net','cal_net']
            totals.append(dict(market=m,sample=sample,**f[cols].sum().to_dict()))
    write(recap,'diagnostics');write(totals,'opportunity')
    print(len(a),'accounts,',z0.orders.sum(),'control orders.',len(pp),'valid proposals,',len(pp[pp.gate]),'main.')
if __name__=='__main__':main()
