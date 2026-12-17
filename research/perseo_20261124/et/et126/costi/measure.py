"""ET126 Cost estimates and order implementation on the archived D2 engine."""
import os, sys, tempfile, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
for s in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[s]='1'
sys.dont_write_bytecode=True
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ET=HERE.parents[1]
sys.path[:0]=[str(ET/'et79'),str(ET/'et96')]
M=['USA','EU','TR']
K=['market','date','side']
def read(p):return pd.read_csv(ET/p,float_precision='round_trip')
def table(df,name):df.to_csv(HERE/(name+'.csv'),index=False,float_format='%.10g')

def composition(h,simulation):
    """Fill tape to quantities after the opening auction, before same-session stops."""
    px=simulation['q']['O']
    fills=simulation['fills']
    i=h.days.get_indexer(fills.date)
    j=h.names.get_indexer(fills.ticker)
    assert min(i)>=0 and min(j)>=0
    reb=fills.kind.eq('REBALANCE').to_numpy()
    assert (~reb==fills.kind.eq('STOP')).all()
    assert np.allclose(px[i[reb],j[reb]],fills.price.values[reb],rtol=0,atol=1.e-10)
    flow=np.zeros_like(px,dtype=float)
    np.add.at(flow,(i,j),fills.notional.values/fills.price.values)
    qty=flow.cumsum(axis=0)
    cash=10000-np.bincount(i,weights=(fills.notional+fills.fee).values,minlength=len(px)).cumsum()
    assert cash.min()>-1e-7 and qty.min()>-1e-7
    nav=np.r_[10000.,cash[:-1]+(qty[:-1]*px[1:]).sum(axis=1)]
    assert np.max(abs(nav-simulation['nav'].values))<1e-7
    np.add.at(qty,(i[~reb],j[~reb]),-fills.notional.values[~reb]/fills.price.values[~reb])
    orders=np.bincount(i[reb],minlength=len(px))
    fees=np.bincount(i[reb],weights=fills.fee.values[reb],minlength=len(px))
    netval=nav-fees
    assert min(netval)>0 and np.abs(qty[:,-2:]).max()<1.e-7
    weights=(qty[:,:-2]*px[:,:-2])/netval[:,None]
    return np.c_[weights,1-weights.sum(1)],orders

def split(q):
    return np.r_[q[:-2],1-q[:-2].sum()]

def execute(h,base,inp,c):
    out=[]
    requested={}
    for rule,obj,lag in [('base',base,0),('lag',c.run_native(h.pk,h.tape,'lag'),1)]:
        w,orders=composition(h,obj)
        for t in inp[inp.side==1].itertuples():
            src=h.days.get_loc(t.date)
            k=src+lag
            assert np.allclose(obj['tape'][k],h.tape[src],rtol=0,atol=1.e-12)
            raw=split(h.tape[src])
            assert min(raw)>-1.e-10 and len(raw)==w.shape[1]
            b=obj['book']['ledger'][k]
            assert abs(b[2])<1.e-10
            tar=split(obj['book']['targets'][k]*b[1])
            l1=lambda x,y: 5000*abs(x-y).sum()
            if not lag: requested[src]=tar.copy()
            hit=(raw[:-1]>1.e-8)
            out.append(dict(market=h.m,date=t.date,rule=rule,delay=lag,
                  names=int(hit.sum()),held=int(((w[k,:-1]>1.e-8)&hit).sum()),orders=orders[k],
                  blocked=int(b[11]),rebalanced=int(b[3]),target_bp=l1(raw,w[k]),
                  after_controls_bp=l1(tar,w[k]),risk_bp=l1(raw,tar),
                  scheduled_bp=l1(raw,w[src]),same_plan_bp=l1(requested[src],w[src]),
                  delivered_later_bp=l1(requested[src],w[k]),
                  exact_orders=int(bool(b[3]) and l1(tar,w[k])<1.e-5)))
    return pd.DataFrame(out)

def allocation(h,obj,k):
    """Value all quantities immediately after the rebalance, excluding intraday stops."""
    f=obj['fills']
    day=h.days[k]
    mask=(f.date<day)|((f.date==day)&f.kind.eq('REBALANCE'))
    v=f[mask]
    qty=np.bincount(h.names.get_indexer(v.ticker),weights=(v.notional/v.price).values,minlength=len(h.names))
    cash=10000-(v.notional+v.fee).sum()
    assert cash>-1e-7 and qty.min()>-1e-7 and abs(qty[-2:]).max()<1.e-7
    value=qty*h.q['O'][k]
    nav=value.sum()+cash
    assert abs(nav+v.loc[v.date==day,'fee'].sum()-obj['nav'].iat[k])<1.e-7
    return split(value/nav)
def target(obj,k):
    b=obj['book']['ledger'][k]
    assert abs(b[2])<1.e-10
    return split(obj['book']['targets'][k]*b[1])

def study(m):
    import engine96 as e
    inp=read('et96/out/inputs.csv')
    inp=inp[(inp.market==m)&(inp.date>='2022-01-01')].copy()
    assert len(inp)==116 and not inp.duplicated(K).any()
    assert (inp.last_price<inp.date).all() and (inp.latest_plan<inp.date).all()
    tgt=read('et96/out/targets.csv').query("scope=='native'")
    a=inp.query("reason=='ok'").merge(tgt,on=K,how='left',validate='1:1')
    assert all(a.last_price<a.date) and a.cost.notna().all()
    rows=[]
    with e.data(m) as h:
        base=e.c.run_native(h.pk,h.tape,'base')
        prior=read('et118/out/nav_'+m+'.csv.gz')
        assert prior.date.to_list()==h.days.strftime('%Y-%m-%d').to_list()
        assert np.max(abs(base['nav'].values-prior.hold_on.values))<1.e-7
        check=execute(h,base,inp,e.c)
        print(m, 'base and delayed controls ok',flush=True)
        for idx,t in enumerate(a.itertuples()):
            k=h.days.get_loc(t.date)
            j=h.names.get_indexer([t.buy,t.sell] if t.side==1 else [t.sell,t.buy])
            assert min(j)>=0 and h.q['events'][k]
            assert np.allclose(h.tape[k,j], [t.buy0,t.sell0] if t.side==1 else [t.sell0,t.buy0])
            assert abs(t.amount-.1*h.tape[k,j].sum())<1.e-12
            nxt=np.flatnonzero(h.q['events'][k+1:])
            end=k+1+int(nxt[0]) if len(nxt) else len(h.days)-1
            alt=e.alternate(h,k,j,t.side,end)
            capital=base['nav'].iat[k]
            assert np.max(abs(alt['nav'].values[:k+1]-base['nav'].values[:k+1]))<1e-7
            def opening(d):
                f=d['fills']
                return f.loc[(f.date==h.days[k])&(f.kind=='REBALANCE'),'fee'].sum()
            observed=(opening(alt)-opening(base))/capital
            # At the due open, delaying only the transfer leaves UNICA unchanged.
            goal=target(alt,k)
            actual=allocation(h,alt,k)
            scheduled=allocation(h,base,k)
            dist=lambda a,b: 5000*abs(a-b).sum()
            late=distance_late=unmet=np.nan
            if (k+1)<end:
                pos=e.alternate(h,k+1,j,t.side,end)
                assert np.max(abs(pos['nav'].values[:k+2]-base['nav'].values[:k+2]))<1e-7
                next_open=allocation(h,pos,k+1)
                late=dist(goal,next_open)
                distance_late=dist(target(pos,k+1),next_open)
                unmet=int(next_open[j[int(t.side<0)]]<1.e-8)
            timing=dict(due_now=dist(goal,actual),due_lag=dist(goal,scheduled),delivered_lag=late,
                        updated_lag=distance_late,unmet_lag=unmet,unmet_now=int(actual[j[int(t.side<0)]]<1.e-8),
                        now_raw=dist(split(alt['tape'][k]),actual),now_reb=int(alt['book']['ledger'][k,3]))
            cycle=np.nan
            if pd.notna(t.end):
                assert h.days[end]==pd.Timestamp(t.end)
                aa,paid,n=e.pnl(alt,h,k,end)
                bb,kept,p=e.pnl(base,h,k,end)
                cycle=(paid-kept)/capital
                assert n==t.orders and p==t.keep_orders
                assert abs(cycle-t.fee)<1.e-10
                assert abs((aa-bb).sum()/capital-cycle-t.net)<1.e-9
            assert abs(t.cost-(t.quoted_fee-t.keep_fee)/t.prevalue)<1.e-12
            rows.append(dict(market=m,date=t.date,side=t.side,**timing,opening=observed*10000,native=cycle*10000,
                             ET96=t.cost*10000,flat=30*t.amount+20000/t.prevalue,zero=0.))
            if idx%25==0:print(m,idx+1,'of',len(a),flush=True)
    return pd.DataFrame(rows),check

def replay():
    with tempfile.TemporaryDirectory() as work:
        os.environ['ET79_Q']=work
        import core79
        core79.restore()
        with ProcessPoolExecutor(3) as pool:
            jobs=list(pool.map(study,M))
    return tuple(pd.concat(s,ignore_index=True) for s in zip(*jobs))

def bands(series,key):
    from itertools import combinations
    r=[]
    for m in M:
        sub=series[m]
        for a,b in combinations(sub.columns,2):
            r.append((m,a,b,sub[a]-sub[b]))
    vals=np.stack([x[3].values for x in r],axis=1)
    n=len(vals)
    mu=vals.mean(axis=0)
    out=[]
    for block in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,-(-n//block),1))+np.arange(block))%n
        boot=vals[i.reshape(12000,-1)[:,:n]].mean(axis=1)
        sd=boot.std(axis=0,ddof=1);ok=(sd>1e-14)&(n>=24)
        q=np.quantile((abs(boot[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
        for j,(m,a,b,s) in enumerate(r):
            h=q*sd[j] if ok[j] else np.nan
            out.append(dict(layer=key,market=m,model_a=a,model_b=b,n=n,block=block,
                           mae_a_minus_b=mu[j],lo=mu[j]-h,hi=mu[j]+h))
    return out

def report(cost,execution):
    compact=[];details=[];intervals=[];exec_rows=[]
    def add(layer,model,x):
        compact.append(dict(layer=layer,model=model,**{m:x[m] for m in M},unit='pb',better='min'))
    def by_month(g,metric):
        k=g.groupby(['month','market'])[metric].mean().unstack('market')
        return k.dropna()
    for scope,layer in [('opening','Costi apertura'),('native','Costi rinnovo')]:
        u=cost.dropna(subset=[scope]).copy()
        u['month']=u.date.str[:7]
        assert u.groupby(['market','month']).side.nunique().eq(2).all()
        choices={'ET96':'ET96','flat':'Due gambe e due ticket','zero':'Zero'}
        for key in choices:u['mae_'+key]=abs(u[key]-u[scope])
        w=by_month(u,['mae_'+key for key in choices])
        paired=u[u.month.isin(w.index)]
        d={m:pd.DataFrame({key:w['mae_'+key,m] for key in choices}) for m in M}
        intervals+=bands(d,layer)
        for key,label in choices.items():
            add(layer,label,{m:d[m][key].mean() for m in M})
            for sample,v in [('appaiato',paired),('locale',u),('dal2024',paired[paired.month>='2024'])]:
                for m,g in v.groupby('market'):
                    err=g[key]-g[scope]
                    details.append(dict(layer=layer,sample=sample,market=m,model=label,
                        plans=g.month.nunique(),actions=len(g),mean_cost_bp=g[scope].mean(),
                        mae_bp=err.abs().mean(),rmse_bp=np.sqrt((err**2).mean()),bias_bp=err.mean(),
                        zero_realized=int((abs(g[scope])<1e-8).sum()),p95_abs_bp=err.abs().quantile(.95)))
    for rule,label in [('base','Apertura del piano'),('lag','Una seduta dopo')]:
        u=execution[execution.rule==rule].copy()
        assert len(u)==174 and u.groupby('market').date.nunique().eq(58).all()

        for sample,v in [('appaiato',u),('dal2024',u[u.date>='2024'])]:
            for m,g in v.groupby('market'):
                exec_rows.append(dict(sample=sample,market=m,model=label,plans=len(g),targets=g.names.sum(),
                    held=g.held.sum(),open_orders=g.orders.sum(),blocked=g.blocked.sum(),rebalanced=g.rebalanced.sum(),
                    mean_distance_plan_bp=g.target_bp.mean(),p95_distance_plan_bp=g.target_bp.quantile(.95),
                    distance_after_controls_bp=g.after_controls_bp.mean(),distance_controls_plan_bp=g.risk_bp.mean(),
                    mean_distance_at_original_date_bp=g.scheduled_bp.mean(),same_target_due_bp=g.same_plan_bp.mean(),
                    same_target_at_execution_bp=g.delivered_later_bp.mean(),exact_rebalances=g.exact_orders.sum()))
    # Compare one delayed tilt with the same UNICA state and the *same* post-control
    # target at its original deadline. Diagnostics at actual execution are separate.
    cost=cost.assign(month=cost.date.str[:7])
    # Below 1e-8 bp the reported share error is numerical noise.
    assert cost.due_now.max()<1e-8 and cost.updated_lag.max()<1e-8
    for v in ['due_now','due_lag','delivered_lag','updated_lag','now_raw']:
        cost.loc[cost[v].abs()<1e-8,v]=0.
    common=by_month(cost,['due_now','due_lag'])
    paired=cost[cost.month.isin(common.index)]
    for key,label in [('due_now','Apertura del piano'),('due_lag','Una seduta dopo')]:
        add('Esecuzione',label,common[key].mean())
    tim=[]
    for sample,v in [('appaiato',paired),('locale',cost),('dal2024',paired[paired.month>='2024'])]:
        for m,g in v.groupby('market'):
            tim.append(dict(sample=sample,market=m,plans=g.month.nunique(),actions=len(g),
               now_due_bp=g.due_now.mean(),lag_due_bp=g.due_lag.mean(),now_raw_bp=g.now_raw.mean(),
               rebalanced=g.now_reb.sum(),recipient_held=len(g)-g.unmet_now.sum(),
               available_next=g.delivered_lag.count(),lag_delivered_bp=g.delivered_lag.mean(),
               lag_updated_bp=g.updated_lag.mean(),lag_recipient_held=g.unmet_lag.count()-g.unmet_lag.sum()))
    table(pd.DataFrame(tim),'timing')
    table(pd.DataFrame(compact),'compact')
    table(pd.DataFrame(details),'costs')
    table(pd.DataFrame(intervals),'intervals')
    table(pd.DataFrame(exec_rows),'execution')
    print(pd.DataFrame(compact).to_string(index=False))
if __name__=='__main__':
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,path=line.split()
        with (ET/path).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
    report(*replay())
