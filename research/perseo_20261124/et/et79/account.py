"""ET81 · UNICA, D2 patched quotes in a private copy. Actual charges applied once."""
from core79 import *
import conto as c
import tempfile
from concurrent.futures import ProcessPoolExecutor
def one(m):
    if m=='EU':
        from eu_clock import install
        install()
    s=unpack('actions').query('market==@m').copy()
    s.date=pd.to_datetime(s.date)
    s=s[(s.action==0)|s.projected].copy()
    score=s.groupby('date').alpha.transform('first')
    s['fit']=score.notna()
    s['latest']=pd.to_datetime(s.latest_sel)
    chk=source('prova/out/e_nav.csv.gz').query('market==@m')
    fills=source('prova/out/e_eseguiti.csv.gz').query('market==@m')
    root=c.src.R
    tables=[];decs=[];orders=[];paths=[];summary=[];checks=[]
    def record(out,rule,sc,omit='',baseline=False):
        nav=out['nav'];o=out['fills'];q=out['q']
        price=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
        recon=c.reconcile(price,o,c.CASES[sc][0])
        err=np.max(abs(recon['nav']-nav))
        assert err<1.e-7
        key=rule+'_'+sc+('_'+omit if omit else '')
        if baseline:
            test=chk.query('arm==@rule and scenario==@sc')
            assert list(test.date)==list(nav.index.strftime('%Y-%m-%d'))
            delta=max(abs(nav.values-test.nav.values))
            match=fills.query('arm==@rule and scenario==@sc')[c.FILLS].reset_index(drop=True)
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[c.FILLS].reset_index(drop=True),atol=1.e-7,rtol=0.)
            assert delta<2.e-6
            checks.append(dict(market=m,rule=rule,scenario=sc,nav_diff=delta,n_orders=len(o)))
        else:
            d=out['decisions']
            decs.append(d[['date','action','proposal','reason','challenger','proposed','proposal_cost','proposal_net','scheduled','choices','common_action','diverged']].assign(key=key))
        paths.append(nav.rename(key))
        orders.append(o[['date','ticker','kind','notional','fee']].assign(key=key))
        active=o[o.date>=c.START]
        n=0 if baseline else (out['decisions'].action!=0).sum()
        row=dict(market=m,rule=rule,scenario=sc,key=key,omit=omit,decisions=n,orders=len(active),fees=active.fee.sum(),
                 err=err,**c.summary(nav.loc[c.START:]))
        summary.append(row)
        return row
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**carica(m))
        c.src.R=tmp
        ctrl=c.controls(m)
        for sc in c.CASES:
            for rule in ['UNICA','F7']:
                out=c.run_native(*ctrl[0][rule],sc)
                record(out,rule,sc,baseline=True)
        for rule in ['raw','selected','pooled']:
            f=s.copy()
            f['r01_gross']=f[rule].fillna(0.)
            f['r01']=f.r01_gross-f.cost
            h=c.History(ctrl,f,trail=False)
            for sc in c.CASES:
                res=c.replay('R01',sc,f,history=h)
                record(res,rule,sc)
                if rule=='selected' and sc=='base':
                    ds=res['decisions'].query('action!=0').date.tolist()
                    def drop(dates):
                        o=c.replay('R01','base',f,history=h,omit=frozenset(dates))
                        assert max(abs(o['nav'].loc[:min(dates)]-res['nav'].loc[:min(dates)]))<1e-7
                        assert o['decisions'][o['decisions'].date.isin(dates)].action.eq(0).all()
                        r=record(o,rule,sc,'|'.join(t.strftime('%Y-%m-%d') for t in dates))
                        return r['final']
                    lost=[(drop([dt]),dt) for dt in ds]
                    if len(lost)>=3:drop([d for _,d in sorted(lost)[:3]])
        c.src.R=root
    pack(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(decs,ignore_index=True),'decisions_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    save(summary,'ledger_'+m)
    return summary,checks
if __name__=='__main__':
    with ProcessPoolExecutor(3) as worker:r=list(worker.map(one,M))
    save(sum([v[1] for v in r],[]),'account_checks')
    a=pd.DataFrame(sum([v[0] for v in r],[]))
    b=a[(a.omit=='')&(a.rule=='UNICA')].set_index(['market','scenario'])
    a['delta_unica_pp']=[100*(row.cagr-b.loc[row.market,row.scenario].cagr) for row in a.itertuples()]
    save(a,'accounts')
    print(a[(a.omit=='')&(a.scenario=='base')][['market','rule','decisions','cagr','maxdd','delta_unica_pp']])
