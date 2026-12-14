"""ET15-17: soglie ex ante e variazione puntuale della scadenza."""
from motore12 import *
import warnings
BASES=['UNICA','F7','F8','E14']
MAIN=['Coda','Esiti','Attesa','CodaAttesa','EsitiAttesa']
AUX=['Minimo','Massimo','Limiti','Scala','Paniere','Sempre']
EXTRA=['F8Coda','F8Esiti','F8Attesa','UniAttesa']
def rules(v):
    return BASES+MAIN+(AUX+EXTRA if v=='D2' else [])
def cref(r):
    return 'F8' if r.startswith('F8') else 'UNICA' if r in ['UniAttesa','UNICA','F7'] else 'E14'
def bounds(sig,lo=.055,hi=.12,a=1.):
    return np.clip(sig*3*a,lo,hi)
def lagtotal(a):
    # Value at s is measured to s+5. First usable at s+6.
    return pd.DataFrame(a).rolling(504,min_periods=1).sum().shift(6,fill_value=0.).to_numpy()
def learn(q,valid,base,alt):
    op,lo,pc=[q[k][:,:-2] for k in ('O','L','PC')]
    future=np.roll(op,-5,axis=0)
    ok=valid & np.roll(q['observed'][:,:-2],-5,axis=0) & (future>0)
    ok[-5:]=False
    def cash(d):
        barrier=pc*(1-d); hit=np.minimum(op,lo)<=barrier
        payoff=np.where(hit,np.log(np.minimum(op,barrier)*(1-.0015)/(future*(1+.0015))),0.)
        return payoff
    with np.errstate(divide='ignore',invalid='ignore'):
        delta=cash(alt)-cash(base)
    eligible=ok & np.isfinite(delta) & (abs(delta)>1e-12)
    take=np.zeros_like(eligible);last=np.full(eligible.shape[1],-20)
    for i,j in zip(*np.where(eligible)):
        if i>=last[j]+5:
            take[i,j]=True;last[j]=i
    diff=np.where(take,np.clip(delta,-.2,.2),0.)
    return np.maximum(0.,lagtotal(diff)/(.10+lagtotal(abs(diff)))),lagtotal(take),diff
@lru_cache(maxsize=2)
def signal(v,m,cut=None):
    u=prepare(v,m,cut);c=u.c;q=c.q;sig=c.sig
    op,lo,pc=[q[s][:,:-2] for s in ('O','L','PC')]
    obs=q['observed'][:,:-2];lob=q['low_observed'][:,:-2]
    valid=obs&lob&np.roll(lob,1,axis=0)&(pc>0)&(lo>0)&(op>0)&np.isfinite(op+lo+pc+sig)&(sig>0)
    valid[0]=False
    with np.errstate(invalid='ignore',divide='ignore'):
        adverse=np.where(valid,np.maximum(0.,1-np.minimum(op,lo)/pc),np.nan)
        history=pd.DataFrame(adverse/sig).shift().rolling(504,min_periods=126)
    quant=history.quantile(.99,interpolation='linear').to_numpy()
    n=history.count().to_numpy()
    ratio=np.clip((252+n*quant/3)/(252+n),.04/.055,.15/.12)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        median=np.nanmedian(ratio,axis=1)[:,None]
    pool=np.where(np.isfinite(median),median,1.)
    a=np.where(np.isfinite(ratio),ratio,1.)
    active=np.isfinite(sig)&~c.ma&~(u.score>=.1)
    normal=bounds(sig)
    left,nl,dl=learn(q,valid,normal,bounds(sig,.04,.12))
    right,nr,dr=learn(q,valid,normal,bounds(sig,.055,.15))
    # Do not change any threshold on the back of missing input.
    assert np.isfinite(left+right+a).all() and (left.max()<1 and right.max()<1)
    ds={'E14':normal,'Coda':normal*a,'Esiti':bounds(sig,.055-.015*left,.12+.03*right),
        'Minimo':bounds(sig,.055*a,.12),'Massimo':bounds(sig,.055,.12*a),
        'Limiti':bounds(sig,.055*a,.12*a),'Scala':bounds(sig,a=a),'Paniere':normal*pool}
    ds={k:np.where(active,d,.055) for k,d in ds.items()}
    for d in ds.values():
        assert d.min()>=.04-1e-12 and d.max()<=.15+1e-12 and np.isfinite(d).all()
    target14=target(u,u.con.visible & u.con.state,residual='Limitata')
    target14[:c.start]=c.tape[:c.start]
    return SimpleNamespace(u=u,a=a,median=pool,valid=valid,adv=adverse,active=active,quant=quant,n=n,
        nl=nl,nr=nr,left=left,right=right,dl=dl,dr=dr,ds=ds,t=target14)
class Reopen(reentry.Controller):
    def __init__(self,x,lag,variant,start,only=None):
        super().__init__('SHOCK_DEPTH',x,lag)
        self.variant=variant;self.start=start;self.only=only;self.log={}
    def availability(self,day,locked):
        ids=np.flatnonzero(~self.release)
        caps=super().availability(day,locked)
        rel=ids[self.release[ids]]
        if not len(rel):return caps
        last=day-1-self.lag;conf=self.confirm(rel,last)
        for j,cf in zip(rel,conf):
            k=int(self.stop_day[j]);deep=self.raw_stop[j]<=.92*self.ref[j]
            age=day-k;end=7 if deep else 4;close=self.x.close[last,j]
            weak=bool(np.isfinite(close) and close<=self.raw_stop[j])
            slow=(age==end and ((self.variant=='Attesa' and weak) or (self.variant=='Sempre' and not cf)))
            if self.only is not None:slow &= (k,j)==self.only
            slow &= day>=self.start
            if slow:
                self.release[j]=False; caps[j]=0.
            info=self.log.setdefault((k,j),dict(deep=deep,due=end,decision=day,weak=weak,confirmed=bool(cf),
                 delayed=bool(slow),close=close,known=last))
            if not slow:info['release']=day
        return caps
def run(v,m,r,sc,cut=None,only=None,override=None,customdist=None):
    h=signal(v,m,cut);u=h.u;c=u.c;q=c.q.copy();i=c.start
    base=cref(r);t=(h.t if base=='E14' else c.tape).copy()
    if r=='F7':q['g']=u.b['g7'][:u.n].copy();t=u.b['f7'][:u.n].copy()
    d=np.full_like(q['O'],.055)
    if base!='UNICA':
        key=r.removeprefix('F8').removesuffix('Attesa')
        if not key or key=='Sempre':key='E14'
        d[:,:-2]=h.ds[key]
    if customdist is not None:d[:,:-2]=customdist
    bps,lag,slip=CASES[sc]
    if lag:
        q,t=flussi.delayed(q,t);d=np.vstack([np.full(d.shape[1],.055),d[:-1]])
    d[:i]=.055
    if override is not None:
        k,j,value=override;d[k,j]=value
    q['_u93_distance']=d;q['_u93_entry']=False
    wait='Attesa' if r.endswith('Attesa') else 'Sempre' if r=='Sempre' else 'base'
    ctrl=Reopen(reentry.Inputs(q,c.bm),lag,wait,i,only)
    q['_reentry_controller']=ctrl
    st=[];tr=[];ol=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
       lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',broker=dict(initial=10000.,ticket=1.,impact=bps/10000),
       stop_friction=slip/10000,event_log=st,broker_log=tr,order_log=ol,selection_hook=lambda h,*args:t[h].copy())
    nav,f,err=flussi.equity_check(q,book,tr,st,bps)
    a=flussi.reconcile(pd.DataFrame(q['O'],columns=q['tickers'],index=c.days),f,bps)
    err=max(float(err),np.max(abs(nav-a['nav'])),np.max(abs(a['quantity'][:,:-2]-book['primary_units'][:,:-2]*10000)))
    assert err<1.e-7 and np.isfinite(nav).all() and (nav>0).all(),(m,r,sc,err)
    return SimpleNamespace(c=c,q=q,t=t,d=d,st=st,tr=tr,nav=nav,f=f,a=a,err=err,book=book,ol=ol,sc=sc,r=r,v=v,ctrl=ctrl,h=h)
