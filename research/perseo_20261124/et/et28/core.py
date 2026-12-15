"""Vector weights on the frozen ET12 execution engine. No original source is overwritten."""
import os,sys,inspect,types,copy
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace as NS
from concurrent.futures import ProcessPoolExecutor
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[v]='1'
HOME=Path(__file__).resolve().parent
P=HOME.parent
O=HOME/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et12'/'code'))
import numpy as np,pandas as pd
import estensione as et,engine23,stop_rules,reentry,flussi,broker_cost
from sklearn.covariance import ledoit_wolf
M=['USA','EU','TR']
SC=['base','cost','lag','joint']
def write(x,file):
    pd.DataFrame(x).to_csv(O/(file+'.csv'),index=False,float_format='%.11g')
def capture():
    src=[]
    def record(s,name,mode):
        src.append(s)
        return compile(s,name,mode)
    fn=stop_rules.extended_engine
    types.FunctionType(fn.__code__,dict(fn.__globals__,compile=record))(reentry)
    return src[-1]
def budget(val,old,w,ticket,bps,px,whole):
    if not whole and np.ndim(bps)==0:
        return (*broker_cost.solve_budget(val,old,w,ticket,bps),None,0.)
    # Freeze all share quantities at the open. Hold residual cash in synthetic cash.
    eps=max(1e-12,val*1e-10)
    size=px/10000
    def cost(target):
        d=abs(target-old)
        return np.where(d>eps,ticket+bps*d,0.).sum(),(d>eps).sum()
    eq=val
    for _ in range(50):
        target=w*eq
        if whole:target=np.floor(target/size+1e-11)*size
        fee,n=cost(target)
        if whole:
            if target.sum()+fee<=val+1e-13:break
            eq=min(eq-1e-11,val-fee)
        elif abs(val-fee-eq)<1.e-14:break
        else:eq=val-fee
    else: raise ArithmeticError('budget')
    assert val>fee
    return val-fee,fee,n,target,max(0.,val-fee-target.sum())
def generate():
    src=capture()
    def sub(a,b):
        nonlocal src
        assert src.count(a)==1,a
        src=src.replace(a,b)
    sub("newval,broker_fee,n_orders=solve_budget(val,old_values,desired,broker['ticket']/broker['initial'],broker['impact'])",
    """impact=broker['impact'] if not broker['variable'] else broker['rate'][k]
                newval,broker_fee,n_orders,exact,extra=budget(val,old_values,desired,broker['ticket']/broker['initial'],impact,O[k],broker['whole'])""")
    sub('diff=newval*desired-old_values','diff=(newval*desired if exact is None else exact)-old_values')
    sub("broker['impact']*abs(diff[ii])","(impact[ii] if broker['variable'] else impact)*abs(diff[ii])")
    sub("qty*fill*broker['impact']","qty*fill*(impact[t] if broker['variable'] else broker['impact'])")
    sub("for k in range(D):","for k in range(D):\n        impact=broker['rate'][k] if broker['variable'] else broker['impact']")
    sub('            if literal_wait:\n                bu=0.',"""            if broker['whole']:
                assert nat<0
                units=exact/O[k]
                bu=su=0.
                free=0.
                bu=extra/O[k,bil]
                at=nat
            elif literal_wait:
                bu=0.""")
    sub("order=_fill('PREARM_ALL'", """if broker['delay_new'] and carried_units[t]<=1e-14:continue
            order=_fill('PREARM_ALL'""")
    ctx=dict(engine23.simulate.__globals__,budget=budget)
    exec(compile(src,'<D01K>','exec'),ctx)
    return ctx['simulate']
engine=generate()
def simulate(c,t,d,scenario='base',narrow=False):
    q=c.q.copy()
    bps,lag,slip=et.CASES.get(scenario,(15,0,0))
    if lag:
        q,t=flussi.delayed(q,t); d=np.vstack([np.full(d.shape[1],.055),d[:-1]])
    if scenario=='slip50':slip=50
    rate=None
    if scenario=='variable':
        rate=np.clip(.0015*np.nan_to_num(c.sig,nan=.02)/.015,.0015,.009)
        rate=np.column_stack([rate,np.zeros((len(t),2))])
    broker=dict(initial=10000.,ticket=1.,impact=bps/10000,variable=rate is not None,rate=rate,
                whole=scenario=='intere',delay_new=scenario=='no_primo_stop')
    q['_u93_distance']=d;q['_u93_entry']=False
    q['_reentry_controller']=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,c.bm),lag)
    st=[];tr=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
       lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',broker=broker,
       stop_friction=slip/10000,event_log=st,broker_log=tr,selection_hook=lambda h,*args:t[h].copy())
    nav=book['ledger'][:,0]*1.e4
    assert (nav>0).all() and np.isfinite(nav).all()
    # Independent mark-to-market and holdings reconstruction, also for integer runs.
    ticks=pd.Index(q['tickers']);opens=q['O']
    hits={(s['signal_index'],s['ticker']):s['fill_price'] for s in st}
    i=np.array([a['index'] for a in tr]);j=ticks.get_indexer([a['ticker'] for a in tr])
    v=np.array([a['signed_notional_eur'] for a in tr]);fee=np.array([a['cost_eur'] for a in tr])
    px=opens[i,j].copy()
    for r,a in enumerate(tr):
        if a['kind']=='STOP':px[r]=hits[i[r],a['ticker']]
    assert (j>=0).all() and q['observed'][i,j].all() and (t[i[v>0],j[v>0]]>0).all()
    assert np.max(abs(fee-1-abs(v)*(bps/10000 if rate is None else rate[i,j])))<1e-7
    if broker['whole']: assert abs(v/px-np.round(v/px)).max()<1e-6
    cash=10000-np.bincount(i,v+fee,minlength=len(t)).cumsum()
    qty=np.zeros_like(opens);np.add.at(qty,(i,j),v/px);np.cumsum(qty,axis=0,out=qty)
    err=abs(nav[1:]-cash[:-1]-(qty[:-1]*opens[1:]).sum(1)).max()
    assert err<1e-5 and cash.min()>-1e-5 and qty.min()>-1e-6 and ((qty>1e-6).sum(1)<=10).all(),(err,cash.min(),qty.min())
    mv=qty[:,:-2]*opens[:,:-2]
    eff=mv.sum(1)**2/np.maximum(1e-10,(mv**2).sum(1))
    return NS(held=(qty[:,:-2]>1e-6).sum(1),effective=eff,nav=nav,i=i,j=j,v=v,px=px,fee=fee,st=st,tr=tr,l=book['ledger'],days=c.days,c=c,err=err,t=t,d=d,scenario=scenario)
def stats(x,year=2022):
    k=x.days.searchsorted(str(year)+'-01-01')
    v=x.nav[k:];y=(x.days[-1]-x.days[k]).days/365.2425
    rr=v[1:]/v[:-1]-1;dd=v/np.maximum.accumulate(v)-1
    trade=x.i>=k
    l=x.l[k:-1];n=int(np.ceil(len(rr)*.05))
    return dict(cagr=(v[-1]/v[0])**(1/y)-1,mdd=dd.min(),worst=rr.min(),es5=np.sort(rr)[:n].mean(),
      vol=rr.std(ddof=1)*np.sqrt(252),orders=trade.sum(),stops=l[:,8].sum(),turnover=(abs(x.v[trade])/x.nav[x.i[trade]]).sum()/y,
      exposure=l[:,12].mean(),blocked=l[:,11].sum(),stale=l[:,20].sum(),held=x.held[k:-1].mean(),effective=x.effective[k:-1].mean(),
      cost_pa=(x.fee[trade]/x.nav[x.i[trade]]).sum()/y,error=x.err)
def monthly(x):
    v=pd.Series(x.nav,index=x.days).groupby(x.days.to_period('M')).first().loc['2022-01':]
    assert len(v)==59
    return np.diff(np.log(v.values))
def native(m):
    u=et.prepare('D2',m)
    b,t=et.paths('D2',m,0)
    d=np.full_like(t,.055)
    d[u.c.start:,:-2]=np.where((~u.c.ma & np.isfinite(u.c.sig) & ~(u.score>=.1))[u.c.start:],np.clip(u.c.sig[u.c.start:]*3,.055,.12),.055)
    return u,b,t,d
def fills(x):
    return pd.DataFrame(dict(date=x.days[x.i],ticker=x.c.q['tickers'][x.j],kind=[a['kind'] for a in x.tr],price=x.px,notional=x.v,fee=x.fee))
def parity():
    s=et.read(et.R/'serie_fasi.csv.gz')
    f=et.read(et.R/'ordini_fasi.csv.gz')
    tab=[]
    for m in M:
        u,b,t,d=native(m)
        for scen in SC:
            for ref,code,w,dist in [('UNICA','confronto',b,np.full_like(d,.055)),('F8','combinata',t,d),('F8','confronto',b,d)]:
                x=simulate(u.c,w,dist,scen)
                def sel(frame):
                    return frame[(frame.market==m)&(frame.scenario==scen)&(frame.reference==ref)&(frame.code==code)&(frame.version=='D2')&(frame.phase==0)]
                y=sel(f);a=fills(x)
                e=abs(sel(s).nav.values-x.nav).max()
                pd.testing.assert_frame_equal(y[a.columns].reset_index(drop=True),a,atol=1.e-7,rtol=0.)
                assert e<1e-6
                tab.append(dict(market=m,scenario=scen,ref=ref,code=code,error=e,orders=len(y),**{'nav_check':x.err}))
    write(tab,'parita')
if __name__=='__main__':parity()
