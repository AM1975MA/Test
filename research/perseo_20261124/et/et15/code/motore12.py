from segnali import *
GRID=['D2','storico','severo']
PRIM=['UNICA','F8','Conferma','Conferma_F8','Stabile','Stabile_F8','Misto','Misto_F8']
OTHERS=['Subito','Cinque','Residuo','Immediata','Senza','Limitata','SoloPiano']
BASE=PRIM+['ET07','F7']
ALL=BASE+['NoTrail']+OTHERS+[a+'_F8' for a in OTHERS]
def tasklist():
    for v in GRID:
        for m in MARKETS:
            for r in (ALL if v=='D2' else BASE):
                for sc in CASES:yield v,m,r,sc
def scenario(v,m,r,sc,cut=None,custom=None,fixed=None):
    u=prepare(v,m,cut);c=u.c;b=u.b;q=c.q.copy();i=c.start
    policy='UNICA' if r in ['ET07','F8'] else r.removesuffix('_F8')
    t=proposal(v,m,policy,cut).copy() if custom is None else custom.copy()
    if r=='F7':q['g']=b['g7'][:u.n].copy()
    d=np.full_like(q['O'],.055)
    if r=='ET07' or r.endswith('F8'):
        ok=np.isfinite(c.sig)&~c.ma
        if r!='ET07':ok &= ~(u.score>=.10)
        d[:,:-2]=np.where(ok,np.clip(c.sig*3,.055,.12),.055)
    bps,lag,slip=CASES[sc]
    if lag:
        q,t=flussi.delayed(q,t);d=np.vstack([np.full(d.shape[1],.055),d[:-1]])
    d[:i]=.055
    if fixed is not None:d[fixed]=.055
    q['_u93_distance']=d;q['_u93_entry']=False
    q['_reentry_controller']=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,c.bm),lag)
    st=[];tr=[];ol=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
       lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',broker=dict(initial=10000.,ticket=1.,impact=bps/10000),
       stop_friction=slip/10000,event_log=st,broker_log=tr,order_log=ol,selection_hook=lambda h,*args:t[h].copy())
    nav,f,err=flussi.equity_check(q,book,tr,st,bps)
    a=flussi.reconcile(pd.DataFrame(q['O'],columns=q['tickers'],index=c.days),f,bps)
    err=max(float(err),np.max(abs(nav-a['nav'])),np.max(abs(a['quantity'][:,:-2]-book['primary_units'][:,:-2]*10000)))
    assert err<1.e-7 and np.isfinite(nav).all() and (nav>0).all(),(m,r,sc,err)
    return SimpleNamespace(c=c,b=b,q=q,t=t,d=d,st=st,tr=tr,nav=nav,f=f,a=a,err=err,book=book,ol=ol,sc=sc,r=r,v=v)
def metrics(x):
    v=x.nav[x.c.start:];days=x.c.days[x.c.start:]
    y=(days[-1]-days[0]).days/365.2425
    rr=v[1:]/v[:-1]-1;dd=v/np.maximum.accumulate(v)-1
    n=int(np.ceil(len(rr)*.05))
    best=0;run=0
    for z in dd:
        run=run+1 if z<0 else 0;best=max(best,run)
    f=x.f[x.f.date>=BEGIN];l=x.book['ledger'][x.c.start:-1]
    w=f.notional.abs()/f.date.map(pd.Series(v,index=days))
    return dict(cagr=(v[-1]/v[0])**(1/y)-1,mdd=dd.min(),underwater=best,worst1=rr.min(),worst5=(v[5:]/v[:-5]-1).min(),
        es5=np.partition(rr,n-1)[:n].mean(),capital=10000*v[-1]/v[0],annvol=rr.std(ddof=1)*np.sqrt(252),days=len(v)-1,
        orders=len(f),stops=(f.kind=='STOP').sum(),reentry=sum(e['kind']=='REENTRY' and e['index']>=x.c.start for e in x.ol),
        fees=f.fee.sum(),annual_cost=((f.fee/f.date.map(pd.Series(v,index=days))).sum()+l[:,7]@(10000/v[:-1]))/y,
        turnover=w.sum()/y,small=(w<.01).sum(),exposure=l[:,12].mean(),blocked=l[:,11].sum(),stale=l[:,20].sum(),
        shock=l[:,9].sum(),crisis=(x.q['g'][x.c.start:-1]<1).sum(),min_cash=x.a['cash'].min(),error=x.err)
