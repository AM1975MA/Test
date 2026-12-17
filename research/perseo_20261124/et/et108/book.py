"""ET110. D2 replay on frozen estimates. Reprice the same exchange, never undo a veto."""
from forecast import *
import conto as engine
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
def account(m):
    if m=='EU':
        from eu_clock import install
        install()
    r=engine.load_scores().query("market==@m")
    f=read('decisions').query("market==@m").copy()
    f.date=pd.to_datetime(f.date)
    s=r[(r.action==0)|r.set_index(['date','action']).index.isin(f.set_index(['date','action']).index)].copy()
    assert len(s)==58+len(f)
    f=f.set_index('date')
    test=s[s.action!=0].set_index('date')
    for col in ['old','challenger','weight','cost']:
        pd.testing.assert_series_equal(test[col],f[col],check_dtype=False,rtol=0.,atol=1.e-10)
    root=engine.src.R
    paths=[];orders=[];dec=[];records=[];checks=[];months=[]
    oldnav=z.source('prova/out/e_nav.csv.gz').query('market==@m')
    oldorders=z.source('prova/out/e_eseguiti.csv.gz').query('market==@m')
    ref=previous('et105/out/accounts').query("market==@m and rule=='pair' and omit.isna()").set_index('scenario')
    end_map=previous('et105/out/events').query("market==@m").set_index('date').native_end.to_dict()
    def record(out,rule,scenario,omit='',why=''):
        key=rule+'_'+scenario+('_'+why+'_'+omit if omit else '')
        nav=out['nav'];o=out['fills'];q=out['q']
        px=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
        recon=engine.reconcile(px,o,engine.CASES[scenario][0])
        delta=np.max(abs(recon['nav']-nav))
        assert delta<1.e-7
        ns=0
        if rule in ['UNICA','F7']:
            a=oldnav.query("arm==@rule and scenario==@scenario")
            error=max(abs(nav.values-a.nav.values))
            assert list(a.date)==list(nav.index.strftime('%Y-%m-%d')) and error<2e-6
            match=oldorders.query('arm==@rule and scenario==@scenario')[engine.FILLS].reset_index(drop=True)
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[engine.FILLS].reset_index(drop=True),atol=1.e-7,rtol=0.)
            checks.append(dict(market=m,rule=rule,scenario=scenario,orders=len(o),nav_error=error))
        else:
            d=out['decisions'].copy()
            assert len(d)==58
            d['expected']=d.date.map(f.action)
            assert ((d.action==0)|(d.action==d.expected)).all()
            quote=out['quotes'].query('action!=0').set_index('date')
            assert quote.index.is_unique
            d['challenger_cost']=d.date.map(quote.cost)
            d['ref_candidate']=d.date.map(f.challenger)
            d['precheck']=d.date.map(f[rule+'_go']).eq(True)
            assert (~(d.action>0)|d.precheck).all()
            assert (d.loc[d.action>0,'net']>1.e-12).all()
            d['active_days']=0
            d['open_weight']=0.
            d['bought']=False
            d['effective_end']=''
            for ix,t in d.loc[d.action>0].iterrows():
                start=nav.index.get_loc(t.scheduled)
                j=px.columns.get_loc(t.ref_candidate)
                end=end_map[t.date.strftime('%Y-%m-%d')]
                stop=len(nav)-1 if pd.isna(end) else min(len(nav)-1,nav.index.get_loc(pd.Timestamp(end))+engine.CASES[scenario][1])
                assert stop>start
                d.loc[ix,'effective_end']=nav.index[stop].strftime('%Y-%m-%d')
                d.loc[ix,'active_days']=int((recon['quantity'][start:stop,j]>1.e-7).sum())
                d.loc[ix,'open_weight']=recon['quantity'][start,j]*px.iloc[start,j]/nav.iloc[start]
                d.loc[ix,'bought']=bool(((o.date>=t.scheduled)&(o.date<nav.index[stop])&(o.ticker==t.ref_candidate)&(o.notional>0)).any())
            ns=d.action.ne(0).sum()
            dec.append(d[['date','scheduled','action','expected','reason','ref_candidate','net','precheck','challenger_cost','a','b','A','B','active_days','open_weight','bought','effective_end']].assign(key=key))
        paths.append(nav.rename(key))
        orders.append(o[engine.FILLS].assign(key=key))
        acts=o[o.date>=engine.START]
        v=nav.loc[engine.START:]
        daily=v.groupby(v.index.to_period('M')).first();assert len(daily)==59
        for dt,x,y in zip(daily.index,daily.values,daily.values[1:]):
            months.append(dict(market=m,key=key,month=str(dt),log=np.log(y/x)))
        met=engine.summary(v)
        row=dict(market=m,rule=rule,scenario=scenario,key=key,omit=omit,why=why,decisions=ns,orders=len(acts),
            stops=acts.kind.eq('STOP').sum(),fees=acts.fee.sum(),annual_turnover=(acts.notional.abs()/nav.loc[acts.date].values).sum()/met['years'],
            reentry=int(out['book']['risk_trace'][nav.index>=engine.START,5].sum()),err=delta,**met)
        if rule=='pair':
            for k in ['decisions','orders','stops','fees','cagr','maxdd','final']:
                assert abs(row[k]-ref.loc[scenario,k])<1e-7,(m,scenario,k,row[k],ref.loc[scenario,k])
        records.append(row)
        return row
    with TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        engine.src.R=tmp
        ctrl=engine.controls(m)
        for sc in engine.CASES:
            for rule in ['F7','UNICA']:record(engine.run_native(*ctrl[0][rule],sc),rule,sc)
        for rule in MOD:
            g=s.copy();g['fit']=True
            value=np.where(g.date.map(f[rule+'_go']).eq(True),g.date.map(f[rule+'_gross']),-1.)
            g['r01_gross']=np.where(g.action.ne(0),value,0.)
            g['r01']=g.r01_gross-g.cost
            h=engine.History(ctrl,g,trail=False)
            for sc in engine.CASES:
                res=engine.replay('R01',sc,g,history=h)
                record(res,rule,sc)
                if rule=='sym' and sc=='base':
                    days=res['decisions'].query('action!=0').date.tolist()
                    def drop(dates,why):
                        o=engine.replay('R01','base',g,history=h,omit=frozenset(dates))
                        assert max(abs(o['nav'].loc[:min(dates)]-res['nav'].loc[:min(dates)]))<1e-7
                        assert o['decisions'][o['decisions'].date.isin(dates)].action.eq(0).all()
                        return record(o,rule,sc,'|'.join(t.strftime('%Y-%m-%d') for t in dates),why)['final']
                    lost=[(drop([dt],'one'),dt) for dt in days]
                    if lost:drop([d for _,d in sorted(lost)[:3]],'best3')
                    omitted=pd.to_datetime(previous('et83/out/events').query("market==@m and status!='ok'").date)
                    bad=[d for d in days if d in set(omitted)]
                    if bad:drop(bad,'missing')
        engine.src.R=root
    pack(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(dec,ignore_index=True),'actions_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    print(m,len(records),'done',flush=True)
    return records,checks,months
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:results=list(ex.map(account,M))
    a=pd.DataFrame(sum([x[0] for x in results],[]))
    for k in ['UNICA','F7','pair','adj']:
        base=a[(a.rule==k)&(a.omit=='')].set_index(['market','scenario'])
        for col in ['cagr','maxdd']:
            a['delta_'+col+'_'+k]=[100*(getattr(v,col)-base.loc[(v.market,v.scenario),col]) for v in a.itertuples()]
    write(a,'accounts');write(sum([x[1] for x in results],[]),'controls');pack(pd.DataFrame(sum([x[2] for x in results],[])),'months')
    print(a.query('omit=="" and scenario=="base"')[['market','rule','decisions','orders','cagr','maxdd','delta_cagr_UNICA']])
