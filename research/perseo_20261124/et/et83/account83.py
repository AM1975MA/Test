"""Simulate identities on the original engine. +/-1 in mechanical rules are decision flags, never return estimates."""
from decision import *
import conto as engine
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
def account(m):
    if m=='EU':
        from eu_clock import install
        install()
    s=c.unpack('actions').query('market==@m and (action==0 or projected)').copy()
    f=read('forecast').query('market==@m').set_index('date')
    s['gate']=s.date.map(f.gate)
    s.date=pd.to_datetime(s.date)
    s.latest=pd.to_datetime(s.latest)
    assert (s.latest<s.date).all()
    histfit=s.groupby('date').alpha.transform('first').notna()
    root=engine.src.R
    paths=[];orders=[];dec=[];records=[];checks=[]
    def record(out,rule,scenario,omit=''):
        key=rule+'_'+scenario+('_'+omit if omit else '')
        nav=out['nav'];o=out['fills'];q=out['q']
        px=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
        recon=engine.reconcile(px,o,engine.CASES[scenario][0])
        delta=np.max(abs(recon['nav']-nav))
        assert delta<1.e-7
        ns=0
        if rule in ['UNICA','F7','legacy']:
            ref='raw' if rule=='legacy' else rule
            oldkey=ref+'_'+scenario
            error=max(abs(nav.values-reference[oldkey].values))
            assert list(reference.date)==list(nav.index.strftime('%Y-%m-%d')) and error<2e-6
            match=oldorders[oldorders.key==oldkey].reset_index(drop=True).drop(columns='key')
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[match.columns].reset_index(drop=True),atol=1.e-7,rtol=0.)
            checks.append(dict(market=m,rule=rule,scenario=scenario,orders=len(o),nav_error=error))
        if rule not in ['UNICA','F7']:
            d=out['decisions'].copy()
            assert len(d)==58
            d['expected']=d.date.dt.strftime('%Y-%m-%d').map(f.action)
            assert ((d.action==0)|(d.action==d.expected)).all()
            d['vetoed']=d.date.dt.strftime('%Y-%m-%d').map(f.veto)
            assert not (d.vetoed&(d.action>0)).any()
            # Mechanical selectors have no predicted excess return. Store the quoted cost of the challenger even on a refusal.
            quote=out['quotes'].query('action!=0').set_index('date')
            assert quote.index.is_unique
            d['challenger_cost']=d.date.map(quote.cost)
            d['ref_candidate']=d.date.dt.strftime('%Y-%m-%d').map(f.challenger)
            d['precheck']=d.date.dt.strftime('%Y-%m-%d').map(f.gate)
            assert d.challenger_cost.dropna().abs().max()<1
            if rule=='gate':assert (~(d.action>0)|d.precheck).all()
            ns=d.action.ne(0).sum()
            dec.append(d[['date','scheduled','action','expected','reason','ref_candidate','vetoed','precheck','challenger_cost','a','b','A','B']].assign(key=key))
        paths.append(nav.rename(key))
        orders.append(o[['date','ticker','kind','notional','fee']].assign(key=key))
        acts=o[o.date>=engine.START]
        v=nav.loc[engine.START:]
        days=v.index[(v>=v.cummax())]
        uw=pd.Series(v.index,index=v.index).sub(pd.Series(v.index,index=v.index).where(v>=v.cummax()).ffill()).dt.days.max()
        row=dict(market=m,rule=rule,scenario=scenario,key=key,omit=omit,decisions=ns,orders=len(acts),
            stops=acts.kind.astype(str).str.lower().str.contains('stop').sum(),fees=acts.fee.sum(),
            notional=acts.notional.abs().sum(),underwater_days=uw,err=delta,**engine.summary(v))
        records.append(row)
        return row
    reference=c.unpack('nav_'+m)
    oldorders=c.unpack('orders_'+m)
    with TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**c.carica(m))
        engine.src.R=tmp
        ctrl=engine.controls(m)
        for sc in engine.CASES:
            for rule in ['F7','UNICA']:record(engine.run_native(*ctrl[0][rule],sc),rule,sc)
        for rule in ['legacy','all','greedy','both','gate']:
            g=s.copy()
            g['fit']=histfit if rule=='legacy' else True
            action=g.action.ne(0)
            if rule in ['legacy','greedy']:value=g.raw
            elif rule=='all':value=1.
            elif rule=='gate':value=np.where(g.gate,1.,-1.)
            else:value=np.where(g.gate&(g.raw>1e-12),g.raw,-1.)
            g['r01_gross']=np.where(action,value,0.)
            g['r01']=g.r01_gross-g.cost
            h=engine.History(ctrl,g,trail=False)
            for sc in engine.CASES:
                res=engine.replay('R01',sc,g,history=h)
                record(res,rule,sc)
                if rule=='gate' and sc=='base':
                    days=res['decisions'].query('action!=0').date.tolist()
                    def drop(dates):
                        o=engine.replay('R01','base',g,history=h,omit=frozenset(dates))
                        assert max(abs(o['nav'].loc[:min(dates)]-res['nav'].loc[:min(dates)]))<1e-7
                        assert o['decisions'][o['decisions'].date.isin(dates)].action.eq(0).all()
                        return record(o,rule,sc,'|'.join(t.strftime('%Y-%m-%d') for t in dates))['final']
                    lost=[(drop([dt]),dt) for dt in days]
                    if len(lost)>1:drop([d for _,d in sorted(lost)[:3]])
        engine.src.R=root
    zipped(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    zipped(pd.concat(dec,ignore_index=True),'decisions_'+m)
    zipped(pd.concat(orders,ignore_index=True),'orders_'+m)
    print(m,len(records),'done',flush=True)
    return records,checks
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:results=list(ex.map(account,M))
    a=pd.DataFrame(sum([x[0] for x in results],[]))
    for k in ['UNICA','F7','all','greedy']:
        base=a[(a.rule==k)&(a.omit=='')].set_index(['market','scenario'])
        for col in ['cagr','maxdd']:
            a['delta_'+col+'_'+k]=[100*(getattr(v,col)-base.loc[(v.market,v.scenario),col]) for v in a.itertuples()]
    save(a,'accounts');save(sum([x[1] for x in results],[]),'controls')
    print(a.query('omit=="" and scenario=="base"')[['market','rule','decisions','orders','cagr','maxdd','delta_cagr_UNICA']])
