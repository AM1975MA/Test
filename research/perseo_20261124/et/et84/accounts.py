"""ET86, replay the frozen picks with D2. Does not export input prices."""
from study import *
import conto as c
from concurrent.futures import ProcessPoolExecutor
import gzip,tempfile
def pack(frame,name):
    b=gzip.compress(frame.to_csv(index=False,float_format='%.17g').encode(),mtime=0,compresslevel=6)
    if len(b)>385000:
        n=len(frame)//2;pack(frame.iloc[:n],name+'_a');pack(frame.iloc[n:],name+'_b')
    else:(O/(name+'.csv.gz')).write_bytes(b)
def run(m):
    if m=='EU':
        from eu_clock import install
        install()
    s=z.unpack('actions').query('market==@m')
    picks=read('decisions').query('market==@m')
    ref=z.read('accounts').query('market==@m')
    ctrl_nav=z.source('prova/out/e_nav.csv.gz').query('market==@m')
    ctrl_fills=z.source('prova/out/e_eseguiti.csv.gz').query('market==@m')
    root=c.src.R
    tables=[];paths=[];orders=[];decisions=[];months=[]
    def record(res,rule,sc,omit=''):
        nav=res['nav'];o=res['fills'];q=res['q']
        price=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
        rec=c.reconcile(price,o,c.CASES[sc][0]); err=max(abs(rec['nav']-nav))
        assert err<1.e-7
        key=rule+'_'+sc
        test=nav.loc[c.START:];active=o[o.date>=c.START]
        met=c.summary(test)
        base=ref[(ref.rule=='UNICA')&(ref.scenario==sc)].iloc[0]
        n=0
        if rule in ['UNICA','F7']:
            old=ctrl_nav.query('arm==@rule and scenario==@sc')
            assert list(old.date)==list(nav.index.strftime('%Y-%m-%d'))
            assert max(abs(nav.values-old.nav.values))<2.e-6
            match=ctrl_fills.query('arm==@rule and scenario==@sc')[c.FILLS].reset_index(drop=True)
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[c.FILLS].reset_index(drop=True),atol=1.e-7,rtol=0.)
            ctl=ref[(ref.rule==rule)&(ref.scenario==sc)].iloc[0]
            assert abs(ctl.cagr-met['cagr'])<1e-10
        else:
            d=res['decisions']
            assert len(d)==58
            n=(d.action!=0).sum()
            if not omit:
                assert (d.loc[d.action!=0,'proposal_net']>1.e-12).all()
                decisions.append(d[['date','scheduled','choices','proposal','action','reason','challenger','proposed','proposal_cost','proposal_net','common_action','diverged']].assign(key=key))
        if not omit:
            paths.append(nav.rename(key))
            orders.append(o[['date','ticker','kind','notional','fee']].assign(key=key))
            # First local opening in each calendar month, last valuation included.
            series=test.groupby(test.index.to_period('M')).first()
            assert len(series)==59
            for dt,x,y in zip(series.index,series.values,series.values[1:]):
                months.append(dict(market=m,key=key,month=str(dt),log=np.log(y/x)))
        annual_turnover=(active.notional.abs()/nav.loc[active.date].to_numpy()).sum()/met['years']
        r=dict(market=m,key=key,rule=rule,scenario=sc,omit=omit,decisions=n,orders=len(active),
            fees=active.fee.sum(),stops=(active.kind=='STOP').sum(),annual_turnover=annual_turnover,
            error=err,delta=100*(met['cagr']-base.cagr),dd_delta=100*(met['maxdd']-base.maxdd),**met)
        tables.append(r);return r['final']
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        c.src.R=tmp
        ctrl=c.controls(m)
        for sc in c.CASES:
            for rule in ['UNICA','F7']:record(c.run_native(*ctrl[0][rule],sc),rule,sc)
        print(m,'controls OK',flush=True)
        for rule in ['ridge','aug']:
            p=picks[picks.model==rule].set_index('date')
            f=s[(s.action==0)|((s.action==s.date.map(p.pick))&(s.date.map(p.gross)>1e-12))].copy()
            f['r01_gross']=np.where(f.action.eq(0),0.,f.date.map(p.gross))
            f['r01']=f.r01_gross-f.cost;f['fit']=True
            f.date=pd.to_datetime(f.date);f.latest=pd.to_datetime(f.latest)
            h=c.History(ctrl,f,trail=False)
            for sc in c.CASES:
                res=c.replay('R01',sc,f,history=h)
                record(res,rule,sc)
                d=res['decisions']
                assert (d.common_action.values==np.where(p.accept,p.pick,0)).all()
                if rule=='aug' and sc=='base':
                    ds=d.query('action!=0').date.tolist()
                    def drop(dates):
                        o=c.replay('R01','base',f,history=h,omit=frozenset(dates),verbose=False)
                        assert max(abs(o['nav'].loc[:min(dates)]-res['nav'].loc[:min(dates)]))<1e-7
                        assert o['decisions'][o['decisions'].date.isin(dates)].action.eq(0).all()
                        return record(o,rule,sc,'|'.join(t.strftime('%Y-%m-%d') for t in dates))
                    print(m,'omissions',len(ds),flush=True)
                    lost=[(drop([dt]),dt) for dt in ds]
                    if len(lost)>1:drop([d for _,d in sorted(lost)[:3]])
        c.src.R=root
    pack(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    pack(pd.concat(decisions,ignore_index=True),'replay_'+m)
    return tables,months
if __name__=='__main__':
    check()
    with ProcessPoolExecutor(3) as worker:r=list(worker.map(run,M))
    write(sum([x[0] for x in r],[]),'accounts')
    write(sum([x[1] for x in r],[]),'months')
    print(read('accounts').query('scenario=="base" and omit.isna()')[['market','rule','decisions','cagr','maxdd','delta']].to_string(index=False))
