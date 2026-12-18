"""ET130 · L10 ex-ante incremental opening cost and L15 constrained tracking.
Run from research/perseo_20261124/et. Nothing here changes the D2 account.
"""
from pathlib import Path
import sys, os, hashlib, argparse, tempfile
from concurrent.futures import ProcessPoolExecutor
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ET = HERE.parent
LOCK = HERE/'lock'/'costi.csv'
OUT = HERE/'out'
M = ['USA','EU','TR']
BASE = ET/'et126'/'costi'
sys.path[:0] = [str(ET/'et79'),str(ET/'et96'),str(BASE)]
import measure as archive

def csv(df, path):
    df.to_csv(path, index=False, float_format='%.17g')

def verify():
    manifest = BASE/'inputs.sha256'
    for line in manifest.read_text().splitlines() + [
            'e8be51296600ed45c3b27dafa59650f5296f97d32cc4e2a5d508f7e31a5a6474  et126/costi/measure.py']:
        digest,path = line.split()
        with (ET/path).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == digest, path

def scheduled(m):
    p=archive.read('et96/out/inputs.csv')
    p=p[(p.market==m)&(p.date>='2022-01-01')].copy()
    assert len(p)==116 and not p.duplicated(archive.K).any()
    assert (p.last_price<p.date).all() and (p.latest_plan<p.date).all()
    return p

def series(h, k, j, state):
    """Cost delta from paired scenarios. No open, order or P&L of day k."""
    import engine96 as e
    reason, capital, baseline = e.quote(h,k,j,*state)
    assert reason == 'ok'
    units,free,bu,su,executed,executed_f,cd,locks,force,controller = state
    owned = units[:-2]*e.c.INITIAL
    held = np.flatnonzero(owned>0)
    needed = np.union1d(held,j)
    p = h.prior[k,needed]
    assert np.isfinite(p).all() and (p>0).all()
    cash = e.c.INITIAL*(free+bu+su+units[-2:].sum())
    close_value = owned[needed]*p
    assert abs(cash+close_value.sum()-capital)<1e-7
    # Roll each of the last 63 complete *synchronous* historical opening
    # scenarios over the current holdings. Other inputs stay as in ET96.
    ii = np.arange(max(0,k-63),k)
    sl = np.ix_(ii,held)
    op,pr = h.q['O'][sl],h.prior[sl]
    ok = (h.q['observed'][sl]&(op>0)&(pr>0)&np.isfinite(pr)&np.isfinite(op)).all(1)
    n = int(ok.sum())
    old = np.tile(close_value,(1+n,1))
    old[1:,np.searchsorted(needed,held)] *= op[ok]/pr[ok]
    values = cash+old.sum(axis=1)
    w = h.tape[k,j]
    sides = [0,1,-1]
    a = np.array([e.tilt(w,s) for s in sides])
    raw = np.c_[a,1-a.sum(1)]
    gap = np.tile(np.r_[h.q['gap'][k-1,j],0.],(3,1))
    target, scale, _ = e.az.restrictions(raw,gap,h.q['ud1'][k-1],h.q['uneg'][k-1],
                        h.q['g'][k],cd,h.q['recovery'][k],np.zeros_like(raw,bool))
    reb = ((np.max(abs(target-np.r_[executed[j],executed[-2:].sum()]),axis=1)>1.e-12)
           |(abs(scale-executed_f)>1.e-12)|bool(force or free>1.e-14))
    if (np.abs(np.delete(executed[:-2],j))>1.e-12).any():
        reb[:]=True
    fees = np.zeros((1+n,3))
    for ix in np.flatnonzero(reb):
        goal = np.zeros_like(old)
        goal[:,np.searchsorted(needed,j)] = target[ix,:2]*scale[ix]
        fees[:,ix] = e.az.budgets(values,old,goal)[1]
    delta = (fees-fees[:,[0]])/values[:,None]
    assert np.allclose(delta[0],[baseline[s][0] for s in sides],rtol=0,atol=1.e-12)
    med = np.median(delta[1:],axis=0) if n>=21 else delta[0]
    return [dict(side=s,prior_count=n,ET96=1e4*delta[0,ix],median63=1e4*med[ix],
                 last_prior=h.days[ii[ok][-1]].strftime('%Y-%m-%d') if n else '',
                 pct_A=target[ix,0]*scale[ix],pct_B=target[ix,1]*scale[ix])
            for ix,s in enumerate(sides) if s]

class Quotes:
    def __init__(self,h,inp):
        self.h=h
        self.entries={h.days.get_loc(t.date):t for t in inp[(inp.reason=='ok')&(inp.side==1)].itertuples()}
        self.rows=[]
    def step(self,k,*state):
        if k not in self.entries:
            return
        t=self.entries[k]
        j=self.h.names.get_indexer([t.buy,t.sell])
        assert min(j)>=0 and self.h.q['events'][k]
        for x in series(self.h,k,j,state):
            assert x['last_prior']<t.date
            self.rows.append(dict(market=t.market,date=t.date,**x))

def lock(m):
    import engine96 as e
    p=scheduled(m)
    with e.data(m) as h:
        ob=Quotes(h,p)
        # Pre-open callbacks see only the control state, never an intervention.
        e.c.run_native(h.pk,h.tape,'base',ob)
    l=pd.DataFrame(ob.rows)
    pi=p[p.reason.eq('ok')]
    u=pi.merge(l,on=archive.K,validate='1:1')
    assert len(pi)==len(u)==len(l)
    assert abs(u.cost*1.e4-u.ET96).max()<1.e-8
    return l

def dist(a,b):
    return 5000*abs(a-b).sum()

def due_weights(h,obj,k):
    """Reconstruct opening execution separately, excluding all same-day stops."""
    px=h.q['O'][k,:-2]
    f=obj['fills']
    q=f[f.date<h.days[k]]
    i=h.names.get_indexer(q.ticker)
    assert (i>=0).all() and (i<len(px)).all()
    old=np.bincount(i,weights=(q.notional/q.price).values,minlength=len(px))*px
    cash=10000.-(q.notional+q.fee).sum()
    nav=old.sum()+cash
    assert abs(nav-obj['nav'].iat[k])<1e-7 and cash>-1e-7 and old.min()>-1e-7
    o=f[(f.date==h.days[k])&(f.kind=='REBALANCE')]
    j=h.names.get_indexer(o.ticker)
    assert (j>=0).all() and (j<len(px)).all()
    assert np.allclose(o.price,px[j],rtol=0,atol=1e-10)
    assert np.allclose(o.fee,1.+.0015*abs(o.notional),rtol=0,atol=1e-8)
    new=old+np.bincount(j,weights=o.notional.values,minlength=len(px))
    balance=cash-o.notional.sum()-o.fee.sum()
    assert new.min()>-1e-7 and balance>-1e-7
    assert abs(new.sum()+balance+o.fee.sum()-nav)<1e-7
    weights=np.r_[new,balance]/(nav-o.fee.sum())
    assert np.allclose(weights,archive.allocation(h,obj,k),atol=1.e-10,rtol=0.)
    return weights,nav,o.fee.sum(),len(o)

def delivery(h,base,t):
    """Local supplemental rebalance at due open from the same inherited state."""
    import engine96 as e
    k=h.days.get_loc(t.date)
    original,nav,fees,orders=due_weights(h,base,k)
    goal=archive.target(base,k)
    did_rebalance=bool(base['book']['ledger'][k,3])
    needed=(original[:-1]>1.e-10)|(goal[:-1]>0.)
    blocked=bool(base['book']['ledger'][k,11] or not h.q['observed'][k,:-2][needed].all())
    before=dist(original,goal)
    corrected=before
    turnover=cost=tickets=0.
    if did_rebalance:
        assert before<1.e-5
    elif not blocked:
        assert fees==0 and orders==0
        # Work in monetary amounts and respect the same order threshold as D2.
        old=np.maximum(0.,original[:-1])*nav
        after,fee,ticket=e.az.budgets(np.array([nav]),old[None,:],goal[None,:-1])
        notional=goal[:-1]*after[0]-old
        use=abs(notional)>max(1.e-8,nav*1.e-10)
        notional[~use]=0.
        paid=use.sum()+.0015*abs(notional).sum()
        assert abs(fee[0]-paid)<1e-7 and use.sum()==ticket[0]
        cash=nav-old.sum()-notional.sum()-paid
        assert cash>-1e-7
        realized=np.r_[old+notional,cash]/(nav-paid)
        assert abs(realized.sum()-1)<1e-10 and realized.min()>-1e-10
        corrected=dist(realized,goal)
        assert corrected<1e-5
        turnover=1e4*abs(notional).sum()/nav
        cost=1e4*paid/nav
        tickets=int(use.sum())
    return dict(market=t.market,date=t.date,native_bp=before,sweep_bp=corrected,
                reb=int(did_rebalance),blocked=int(blocked),extra_orders=int(tickets),
                cost_bp=cost,turnover_bp=turnover)

def evaluate(m):
    import engine96 as e
    p=scheduled(m)
    lock=pd.read_csv(LOCK,float_precision='round_trip')
    pi=p[p.reason.eq('ok')]
    w=pi.merge(lock,on=archive.K,validate='1:1')
    assert len(w)==len(pi) and abs(w.cost*1.e4-w.ET96).max()<1e-8
    costs=[]
    with e.data(m) as h:
        base=e.c.run_native(h.pk,h.tape,'base')
        nav=archive.read('et118/out/nav_'+m+'.csv.gz')
        assert nav.date.to_list()==h.days.strftime('%Y-%m-%d').to_list()
        assert np.max(abs(base['nav'].values-nav.hold_on.values))<1e-7
        impl=[delivery(h,base,t) for t in p[p.side.eq(1)].itertuples()]
        for t in w.itertuples():
            k=h.days.get_loc(t.date)
            j=h.names.get_indexer([t.buy,t.sell] if t.side==1 else [t.sell,t.buy])
            assert min(j)>=0 and h.q['events'][k] and h.days[k].strftime('%Y-%m-%d')==t.date
            nxt=np.flatnonzero(h.q['events'][k+1:])
            end=k+1+int(nxt[0]) if len(nxt) else len(h.days)-1
            alt=e.alternate(h,k,j,t.side,end)
            capital=base['nav'].iat[k]
            assert np.max(abs(alt['nav'].values[:k+1]-base['nav'].values[:k+1]))<1e-7
            now,value,fee,orders=due_weights(h,alt,k)
            baseline=due_weights(h,base,k)[2]
            goal=np.zeros_like(now)
            goal[j]=[t.pct_A,t.pct_B]
            goal[-1]=1.-goal.sum()
            assert dist(archive.target(alt,k),goal)<1.e-5
            error=dist(goal,now)
            assert error<1.e-5 and abs(value-capital)<1.e-7
            measured=1e4*(fee-baseline)/capital
            costs.append(dict(market=m,date=t.date,side=t.side,opening_bp=measured,
                        ET96=t.ET96,median63=t.median63,prior_count=t.prior_count,
                        error_bp=error,orders=orders))
    return pd.DataFrame(costs),pd.DataFrame(impl)

def report(results):
    c,d=[pd.concat(items,ignore_index=True) for items in zip(*results)]
    assert len(c)==334 and len(d)==174
    rows=[]
    for a in c,d:
        a['month']=a.date.str[:7]
    csv(c,OUT/'costi_apertura.csv')
    csv(d,OUT/'costi_esecuzione.csv')
    for (m,mo),g in c.groupby(['market','month']):
        assert len(g)==2 and g.side.nunique()==2
        y=g.opening_bp
        rows.append(dict(layer='L10',market=m,month=mo,n=len(g),
                         ref=abs(g.ET96-y).mean(),new=abs(g.median63-y).mean(),simple=abs(y).mean()))
    for t in d.itertuples():
        ref=0. if t.native_bp<1.e-8 else t.native_bp
        new=0. if t.sweep_bp<1.e-8 else t.sweep_bp
        rows.append(dict(layer='L15',market=t.market,month=t.month,n=1,ref=ref,new=new,simple=ref))
    tab=pd.DataFrame(rows)
    common=tab[tab.groupby(['layer','month']).market.transform('nunique')==3]
    assert common.groupby('layer').month.nunique().to_dict()=={'L10':51,'L15':58}
    mean=common.groupby(['layer','market'])[['ref','new','simple']].mean()
    assert np.allclose(mean.loc['L10','ref'].reindex(M),[.0172,.0074,.0082],atol=5.e-5,rtol=0)
    assert np.allclose(mean.loc['L15','ref'].reindex(M),[.93,4.50,1.93],atol=.005,rtol=0)
    csv(tab,OUT/'costi.csv')
    print(mean)
    print(d.groupby('market')[['extra_orders','cost_bp','turnover_bp']].agg(['sum','mean']))

def main():
    parser=argparse.ArgumentParser()
    args=parser.add_mutually_exclusive_group(required=True)
    args.add_argument('--lock',action='store_true')
    args.add_argument('--score',action='store_true')
    opts=parser.parse_args()
    verify()
    with tempfile.TemporaryDirectory() as work:
        os.environ['ET79_Q']=work
        import core79
        core79.restore()
        with ProcessPoolExecutor(3) as pool:
            result=list(pool.map(lock if opts.lock else evaluate,M))
    if opts.lock:
        frozen=pd.concat(result,ignore_index=True)
        csv(frozen,LOCK)
        print('Frozen ET130 L10/L15 transfers',len(frozen),flush=True)
    else:
        report(result)

if __name__=='__main__':
    main()
