"""ET86B, validate ET83, reprice and compare the no-change account."""
from study import *
from accounts import c,ProcessPoolExecutor,tempfile
def shadow(m):
    if m=='EU':
        from eu_clock import install
        install()
    s=z.unpack('actions').query('market==@m and (action==0 or projected)').copy()
    s.date=pd.to_datetime(s.date);s.latest=pd.to_datetime(s.latest)
    s['fit']=True;s['r01_gross']=s.raw;s['r01']=s.raw-s.cost
    root=c.src.R;checked=[]
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        c.src.R=tmp
        ctrl=c.controls(m);h=c.History(ctrl,s,trail=False)
        for sc in c.CASES:
            res=c.replay('R01',sc,s,history=h,omit=frozenset(s.date),verbose=False)
            base=c.run_native(*ctrl[0]['UNICA'],sc)
            diff=max(abs(res['nav']-base['nav']))
            assert diff<1e-7 and res['decisions'].action.eq(0).all()
            pd.testing.assert_frame_equal(res['fills'][c.FILLS].reset_index(drop=True),base['fills'][c.FILLS].reset_index(drop=True),atol=1e-7,rtol=0.)
            checked.append(dict(market=m,scenario=sc,forced_hold_err=diff,orders=len(base['fills'])))
        c.src.R=root
    return checked
def old(name):return pd.read_csv(HERE.parent/'et83'/'out'/(name+'.csv'),float_precision='round_trip')
def audit():
    p=read('decisions');a=read('accounts');f=read('forecast')
    assert len(p)==348 and not p.duplicated(['market','date','model']).any()
    assert read('coverage').clock.all() and read('prefix').neighbors_invariant.all()
    assert not f.duplicated(['market','date','ticker']).any()
    for x in f.dropna(subset='peers').itertuples():
        names=x.peers.split('|');assert 3<=len(set(names))==len(names)<=5 and x.ticker not in names
    x=p.query("model=='ridge'").merge(old('forecast'),on=['market','date'],suffixes=('','_83'),validate='1:1')
    assert len(x)==174 and (x.pick==x.action.fillna(0)).all()
    assert x.challenger.fillna('').equals(x.challenger_83.fillna(''))
    checks=[];bridge=[];allg=[];summary=[]
    assert len(a)==169 and a.error.max()<1e-7
    gate=old('events').query('status=="ok"')
    for m in M:
        gate_m=gate.query('market==@m')
        row=old('decisions').query('market==@m and view=="own" and rule=="gate"').iloc[0]
        v=gate_m.gate*gate_m.net
        assert np.isclose(100*v.mean(),row.vs_keep_pp) and np.isclose(100*(v-gate_m.net).mean(),row.vs_all_pp)
        assert len(gate_m)==row.n and np.isclose(abs((gate_m.gate-1)*gate_m.net).sum(),(row.avoided_pp+row.missed_pp)/100)
        allg.append(dict(market=m,n=len(v),yes=gate_m.gate.sum(),wins=(v>0).sum(),vs_keep_pp=100*v.mean(),vs_all_pp=100*(v-gate_m.net).mean()))
        nav=pd.read_csv(O/('nav_'+m+'.csv.gz'),float_precision='round_trip',index_col='date')
        orders=pd.read_csv(O/('orders_'+m+'.csv.gz'),float_precision='round_trip')
        replay=pd.read_csv(O/('replay_'+m+'.csv.gz'),float_precision='round_trip')
        ref=old('accounts').query('market==@m and omit.isna()').set_index('key')
        for s in a[(a.market==m)&a.omit.isna()].itertuples():
            v=nav.loc[s.start:,s.key]
            o=orders[(orders.date>=s.start)&(orders.key==s.key)]
            rate=.003 if s.scenario in ['joint','cost'] else .0015
            assert np.allclose(o.fee,1+rate*o.notional.abs(),atol=1e-8,rtol=0)
            assert len(o)==s.orders and abs(o.fee.sum()-s.fees)<1e-7
            assert abs((v.iloc[-1]/v.iloc[0])**(1/s.years)-1-s.cagr)<1.e-10
            assert abs(min(v/v.cummax()-1)-s.maxdd)<1e-12
            if s.rule!='aug':
                b=ref.loc[s.key.replace('ridge','greedy')]
                assert abs(s.cagr-b.cagr)<1.e-10 and b.orders==s.orders and abs(s.maxdd-b.maxdd)<1.e-10
            checks.append(dict(market=m,key=s.key,et83_replica=s.rule!='aug',orders=s.orders,net_check=True))
        monthly=read('monthly').query('market==@m').sort_values('date')
        state=replay.query('key=="aug_base"').set_index('date')
        arr=nav.loc['2022-01-01':,['aug_base','UNICA_base']]
        log=np.log(arr.aug_base/arr.UNICA_base)
        t0=log.loc[monthly.date.iat[0]]-log.iat[0]
        monthly['last']=list(monthly.date.iloc[1:])+[nav.index[-1]]
        monthly['log_gap']=log.loc[monthly['last']].values-log.loc[monthly.date].values
        assert abs(monthly.log_gap.sum()+t0-(log.iat[-1]-log.iat[0]))<1e-10
        monthly['path_action']=state.loc[monthly.date,'action'].values
        monthly['repriced']=state.loc[monthly.date,'diverged'].values
        bridge.extend(monthly[['market','date','last','ready','native','aug','ridge','path_action','repriced','log_gap']].to_dict('records'))
        e=read('events').query('market==@m');w=e.query('accept');g=e.dropna(subset=['gap_fine'])
        assert np.allclose(e.net,e.price-e.cost) and np.allclose(e.benefit,e.earned-e.lost)
        assert np.allclose(e.benefit-e.always,e.avoided-e.missed)
        assert (e.regret>=-1.e-12).all()
        sel=monthly[monthly.ready];diff=sel[sel.diff_act==True]
        peak=w.loc[w.benefit.idxmax()];bp=sel[sel.date==peak.date].iloc[0]
        drops=a[(a.market==m)&a.omit.notna()]
        once=drops[~drops.omit.str.contains('[|]')]
        assert len(once)==(state.action!=0).sum()
        summary.append(dict(market=m,n=len(e),opportunities=len(e[e.allowed]),yes=len(w),wins=(w.net>0).sum(),
          gross_pp=100*w.price.mean(),cost_pp=100*w.cost.mean(),vs_hold=100*e.benefit.mean(),vs_accept=100*(e.benefit-e.always).mean(),
          diff=len(diff),same=len(sel)-len(diff),diff_pp=100*diff.added.mean(),overall_pp=100*sel.added.mean(),
          best=peak.date,best_pp=100*peak.benefit,same_best=not bp.diff_act,no_best=100*e[e.date!=peak.date].benefit.mean(),
          full_log=100*(log.iat[-1]-log.iat[0]),initial_log=100*t0,ready_log=100*sel.log_gap.sum(),
          other_log=100*monthly.loc[~monthly.ready,'log_gap'].sum(),intra=(monthly.native<monthly['last']).sum(),
          repriced=monthly.repriced.sum(),paired=len(g),risk_pp=100*g.gap_risk.mean(),fine_pp=100*g.gap_fine.mean(),
          n_omit=len(once),best_delta=once.delta.max(),minus_top=once.delta.min(),minus_three=drops[drops.omit.str.contains('[|]')].delta.iat[0]))
    write(checks,'checks');write(allg,'gate83');write(summary,'diagnostic');write(bridge,'bridge')
    print(pd.DataFrame(summary).set_index('market').T.to_string())
if __name__=='__main__':
    audit()
    with ProcessPoolExecutor(3) as worker:r=list(worker.map(shadow,M))
    write(sum(r,[]),'hold_checks')
