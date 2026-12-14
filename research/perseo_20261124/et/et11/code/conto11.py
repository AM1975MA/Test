from previsione import *
import previsione
from itertools import product
from types import SimpleNamespace
MAIN=['UNICA','F7','Vol','ET07','F8','Budget']
DIAG=['Pari','PesoF7','NoRiserva','NoTrail','NoCrisi','NoShock','NoStop','Fisso4','Banda','BandaF8','Fisso4F8','F8_05','F8_15']
CORE=['UNICA','F7','F8','Budget']
TEST=['UNICA','ET07','F8','Budget']
SC={**CASES,'slip50':(15,0,50)}
def configurations():
    for m in MARKETS:
        yield from product(['D2'],[m],MAIN+DIAG+(['mensile','origini'] if m=='TR' else []),CASES)
        yield from product(['D2'],[m],TEST,['slip50'])
        yield from product(['storico','severo'],[m],CORE+['ET07'],CASES)
def npz(f):
    with np.load(f) as a:return {k:a[k] for k in a}
@lru_cache(maxsize=3)
def inputs(v,m,cut=None):
    imposta(v,cut or '2024-06-14')
    c=data(m,'cut' if cut else 'main')
    b=npz(D/v/f'{m}_aux.npz')
    score=npz(R/f'{v}_{m}_freno.npz')['score']
    return c,b,score[:len(c.days)]
def scenario(v,m,r,sc,cut=None,edit=None,alternate=None,threshold=None):
    c,b,score=inputs(v,m,cut)
    if alternate is not None:score=alternate
    n=len(c.days);k=np.arange(n);i=c.start
    q=c.q.copy();t=c.tape.copy()
    if r in ['mensile','origini']:
        q=npz(D/(r+'.npz'));t=q.pop('unica')
    if r=='F7':t=b['f7'][:n].copy();q['g']=b['g7'][:n]
    if r in ['PesoF7','Pari']:
        mask=(t[:,:-2]>1.e-10).sum(1)==2
        if r=='PesoF7':t[mask,:-2]=b['f7'][:n][mask,:-2]*t[mask,:-2].sum(1)[:,None]
        else:t[mask,:-2]=(t[mask,:-2]>0)*t[mask,:-2].sum(1)[:,None]*.5
    if r=='NoRiserva':
        risk=b['risk'][:n]
        t[risk,-2]-=.5;t[risk]*=2
    if r=='NoTrail':
        plans=read(D/'piani.csv').query('market==@m').set_index('date')
        p=plans.weight_a.reindex(c.days,method='ffill').fillna(.5).to_numpy()
        t[:]=0;np.add.at(t,(k,q['d1'][0]),p);np.add.at(t,(k,q['d2'][0]),1-p)
        risk=b['risk'][:n];t[risk]*=.5;t[risk,-2]+=.5
    if r=='NoCrisi':q['g']=np.ones(n)
    if r=='NoShock':q['gap']=np.zeros_like(q['gap'])
    if r in ['Banda','BandaF8']:
        for h in range(i,n):
            x,y=t[h,:-2],t[h-1,:-2]
            if ((x>0).sum()==2 and np.array_equal(x>0,y>0) and abs(x.sum()-y.sum())<1.e-12 and
                np.max(abs(x-y))<=1/12+1.e-12):t[h]=t[h-1]
    assert np.min(t)>-1.e-12 and np.allclose(t.sum(1),1)
    d=np.full_like(q['O'],.055)
    if r in ['Vol','ET07','F8','Budget','BandaF8','Fisso4F8','F8_05','F8_15']:
        ok=np.isfinite(c.sig)
        if r!='Vol':ok &= ~c.ma
        if r not in ['Vol','ET07']:ok &= ~(score >= (threshold if threshold is not None else {'F8_05':.05,'F8_15':.15}.get(r,.10)))
        z=np.where(ok,np.clip(c.sig*3,.055,.12),.055)
        if r=='Budget':
            w=t[:,:-2]
            z=np.where(w>0,np.clip(np.minimum(z,.04125/np.maximum(w,1.e-12)),.055,.12),.055)
        d[:,:-2]=z
    bps,lag,slip=SC[sc]
    if lag:
        q,t=flussi.delayed(q,t);d=np.vstack([np.full(d.shape[1],.055),d[:-1]])
    d[:i]=.055
    if edit:
        day,j,dist=edit
        assert .055<=dist<d[day,j];d[day,j]=dist
    q['_u93_distance']=d;q['_u93_entry']=False
    q['_reentry_controller']=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,c.bm),lag)
    if r in ['Fisso4','Fisso4F8']:
        q['_reentry_controller'].config=reentry.Rule(4,4);q['_reentry_controller'].rule='FIX4'
    st=[];tr=[];ol=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=(r!='NoStop'),ordinary_alarm=False,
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
@lru_cache(maxsize=2)
def src(name):
    return read(D/name)
def match(x):
    m=x.c.m;sc=x.sc;r=x.r;days=x.c.days
    def select(d):
        return d[(d.market==m)&(d.scenario==sc)&(d.arm==r)].reset_index(drop=True)
    wt=0.;cash=0.
    if x.v=='D2' and r in ['UNICA','F7'] and sc in CASES:
        ref=select(src('nav_Q.csv.gz'))
        a=select(src('eseguiti_Q.csv.gz'))
        assert pd.DatetimeIndex(ref.date).equals(days)
        dn=np.max(abs(x.nav-ref.nav.values))
        cash=np.max(abs(x.a['cash'][:-1]-ref.cash_after.values[:-1]))
        for side,field in [('a','d1'),('b','d2')]:
            ix=x.q[field][0]
            assert np.array_equal(x.q['tickers'][ix],ref[side].values)
            value=x.t[np.arange(len(days)),ix];value[ix>=x.t.shape[1]-2]=0
            wt=max(wt,np.max(abs(value-ref[side.upper()].values)))
        wt=max(wt,np.max(abs(x.q['g']-ref.gross_cap.values)))
    elif x.v=='storico' and r in ('UNICA','ET07','F8'):
        r='MarketOff' if r=='ET07' else r
        a=select(src('ordini_ET10.csv.gz').rename(columns={'rule':'arm'}))
        ref=src(m+'_ET10.csv.gz');assert pd.DatetimeIndex(ref.date).equals(days[x.c.start:])
        dn=max(abs(x.nav[x.c.start:]-ref[r+'__'+sc].values))
    else:return
    pd.testing.assert_frame_equal(x.f[['date','ticker','kind']],a[['date','ticker','kind']])
    dif=max(np.max(abs(x.f[k].values-a[k].values)) for k in ('price','notional','fee'))
    assert max(dn,dif,cash)<1.e-7 and wt<1.e-10,(m,r,sc,dn,dif,cash,wt)
    return dict(nav_error=dn,weight_error=wt,cash_error=cash,order_error=dif,orders_checked=len(a))
if __name__=='__main__':
    for m in MARKETS:
        for v,r,sc in [('D2','F7','base'),('D2','UNICA','lag'),('storico','F8','base')]:
            x=scenario(v,m,r,sc)
            print(m,r,match(x),flush=True)
