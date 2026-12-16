"""Cross-check clocks, prefix invariance, identities and ledgers. Internal controls."""
from forecast import *
from reentry_signals import propose
from panel import features

def verify():
    x,train=data()
    p=readall('forecasts')
    d=readall('decisions')
    rb=get('reentry_decisions')
    clocks=get('clocks')
    assert (clocks.last_end<clocks.month+'-01').all()
    assert len(clocks)==58 and len(p)==2977 and not p.duplicated(ID).any()
    assert (d[['Percorso','Blocco','Stato']].values==0).all()
    assert len(get('controls'))==54 and get('controls').max_diff.max()<2e-6
    assert len(get('branch_check'))==42 and len(get('shadow_check'))==246
    assert get('shadow_check').max_ad04_diff.max()<1e-9
    checks=[]
    for mo in ['2022-01','2024-06','2026-10']:
        i=list(MONTH).index(mo)
        tr=train[train.month<MONTH[i-1]]
        assert (tr.end<mo+'-01').all()
        query=x[x.month==mo].groupby('market').head(9)
        prefix,_=forecast(tr,query)
        old=p[(p.month==mo)&(p.age<=12)].reset_index(drop=True)
        pd.testing.assert_frame_equal(prefix.reset_index(drop=True),old,atol=1.e-10,rtol=0.)
        pd.testing.assert_frame_equal(orders(prefix),d[(d.month==mo)&d.t.isin(query.t)].merge(query[ID],on=ID).reset_index(drop=True),
                                      check_dtype=False)
        for m in M:
            c=C.load(m)
            s,e=c.bound[i:i+2]
            k=s+12
            cc=C.trim(c,k)
            target=c.original[:k+1].copy()
            target[s:k]=C.target(c,np.zeros(len(MONTH)))[s:k]
            v=C.simulate(cc,target,cc.dist).nav[s:]
            row=query[(query.market==m)&(query.age==12)].iloc[0]
            delta=max(abs(row[h]-val) for h,val in features(v/v[0]).items())
            assert delta<1e-11
            checks.append(dict(market=m,month=mo,last=c.days[k],features_diff=delta,n_predictions=9))
    save(checks,'prefix')
    for (m,mo),g in rb.groupby(['market','month']):
        pv=p[(p.market==m)&(p.month==mo)].head(8)
        pd.testing.assert_frame_equal(pd.DataFrame(propose(pv)),g.head(8).reset_index(drop=True))
    s=pd.concat([get('accounts'),get('reentry_accounts')])
    assert len(s)==540 and s.error.max()<1e-5
    paths=pd.concat([get('monthly.csv.gz'),get('reentry_monthly.csv.gz')])
    assert len(paths)==180*58 and not paths.duplicated(['market','rule','month','scenario']).any()
    checks2=[]
    for m in M:
        c=C.load(m)
        ref=get('nav_ref_'+m+'.csv.gz',True)
        live=get('nav_ad04c_'+m+'.csv.gz',True)
        nav=pd.concat([ref[ref.rule!='Solo'],live[live.rule=='Live']]+[get('nav_'+j+'_'+m+'.csv.gz') for j in ('main','test','back')])
        assert nav.rule.nunique()==10
        for rule,g in nav.groupby('rule'):
            assert (c.days.astype(str)==g.date).all()
            for sc in SC:
                a=s[(s.market==m)&(s.scenario==sc)&(s.rule==rule)&(s.year==2022)].iloc[0]
                w=g[sc].values[c.cal[24:]]
                path=paths[(paths.market==m)&(paths.rule==rule)&(paths.scenario==sc)].sort_values('month')
                diff=max(abs(np.diff(np.log(w))-path.log_return.values))
                years=(c.days[-1]-c.days[c.cal[24]]).days/365.2425
                ann=abs((w[-1]/w[0])**(1/years)-1-a.cagr)
                assert diff<1e-10 and ann<1e-10
                checks2.append(dict(market=m,rule=rule,scenario=sc,monthly_error=diff,annual_error=ann))
    save(checks2,'ledger_check')
    print('AD05 | 81 truncated forecasts, 41 exit prefixes, 54 reference paths, 180 accounts verified')
if __name__=='__main__':verify()
