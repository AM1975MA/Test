"""Only weights change. Everything up to the intervention is the E14 trajectory."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'et28'))
from diversi import *
from apprendi import boot
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.15g')
def get(f):
    return pd.read_csv(OUT/(f+'.csv'),float_precision='round_trip')
MOS=pd.period_range('2022-01','2026-10',freq='M').astype(str)
POL=['E14','Solo','90_10','80_20','75_25','70_30','2su3','60_40','50_50','70_20_10','60_20_20']
# coefficients for E14 and its three possible portfolio roles
W=np.array([[1,0,0,0],[0,1,0,0],[0,.9,.1,0],[0,.8,.2,0],[0,.75,.25,0],[0,.7,.3,0],[0,2/3,1/3,0],[0,.6,.4,0],[0,.5,.5,0],[0,.7,.2,.1],[0,.6,.2,.2]])
PRED=['gap63','pair_rose','volpair','rho','rho10','breadth','dispersion','confirm','gap21','gap126','volratio','divers','resilience','drawgap']
def resolve(w,b):
    return w[1:]+w[0]*np.array([b.w,1.-b.w,0])
def static(rule):
    return np.tile(W[POL.index(rule)],(58,1))
@lru_cache(maxsize=3)
def load_m(m):
    c=setup(m)
    c.monthblocks=[[b for b in c.blocks if b.mi==i] for i in range(58)]
    c.bound=np.array([b[0].k for b in c.monthblocks]+[c.n-1])
    c.firsts=np.array([b.k for b in c.blocks])
    c.lens=np.array([min(b.end,c.n)-b.k for b in c.blocks])
    c.month_id=np.array([b.mi for b in c.blocks])
    c.fav=np.array([b.w for b in c.blocks])
    c.legs=np.array([b.li[:3] for b in c.blocks])
    c.legdays=np.repeat(c.legs,c.lens,axis=0)
    c.first=c.bound[0]
    c.row=np.arange(c.first,c.n)[:,None]
    return c
def desires(c,pol):
    t=pol[c.month_id]
    w=t[:,1:].copy()
    w[:,0]+=t[:,0]*c.fav;w[:,1]+=t[:,0]*(1.-c.fav)
    return w
def allowed(c,count):
    ids=np.column_stack([c.original_ids,np.full(c.n,c.cash,int)])
    ids[c.first:]=np.where(np.arange(3)[None,:]<np.repeat(count,c.lens)[:,None],c.legdays,c.cash)
    ctx=copy.copy(c);ctx.ids=ids;ctx.c=NS(tape=c.original,start=c.start)
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
    z=et.trail(ctx,True)
    return ~(z.visible[c.row,c.legdays]&z.state[c.row,c.legdays])
def target(c,pol,cash=False,mask=None):
    weights=desires(c,pol)
    assert np.min(weights)>=-1.e-10 and np.max(abs(weights.sum(1)-1))<1.e-10
    ww=np.repeat(weights,c.lens,axis=0)
    if mask is None:mask=allowed(c,(weights>0).sum(axis=1))
    w=ww*mask
    one=((w>0).sum(1)==1)&((ww>0).sum(1)>1)
    w[one]=np.minimum(.5,w[one])
    w*=c.factor[c.first:,None]
    if cash:w[:,1:]=0
    a=np.zeros_like(c.original)
    a[c.row,c.legdays]=w;a[:,c.cash]=1.-a.sum(1)
    a[:c.first]=c.original[:c.first]
    a[-1]=c.original[-1]
    assert np.max(abs(a.sum(1)-1))<1.e-10 and np.min(a)>-1.e-10
    return a
def predictors(c):
    X=[]
    for i,sp in enumerate(c.monthblocks):
        b=sp[0];k=b.k;li=b.li[:2]
        p=np.log(c.prev[k-126:k+1,li])
        r=np.diff(p,axis=0)
        s=b.cov[:2,:2];w=np.array([b.w,1-b.w])
        d=pd.DataFrame(p).ffill().values[-1]-np.nanmax(p[-63:],axis=0)
        tail=r[-63:];tail=tail[np.isfinite(tail).all(axis=1)]
        weak=tail[tail[:,0]<=np.quantile(tail[:,0],.2)]
        def gap(h):return np.nansum(r[-h:,0])-np.nansum(r[-h:,1])
        x=[*c.x[i],float(b.w>.74),gap(21),gap(126),.5*np.log(s[0,0]/s[1,1]),1.-np.sqrt((w@s@w)/s[0,0]),np.mean(weak[:,1]-weak[:,0]),d[0]-d[1]]
        X.append(dict(market=c.m,month=MOS[i],date=c.days[k],cutoff=c.days[k-1],end=c.days[c.bound[i+1]],fav=c.q['tickers'][li[0]],other=c.q['tickers'][li[1]],third=c.q['tickers'][b.li[2]],events=len(sp),fallback=c.meta[i]['fallback'],last_missing=int((~np.isfinite(p[-1])).sum()),joint63=len(tail),**dict(zip(PRED,x))))
    assert np.isfinite(pd.DataFrame(X)[PRED].to_numpy()).all()
    return X
def trim(c,end):
    v=copy.copy(c);n=end+1
    v.n=n;v.days=c.days[:n]
    v.q={k:(x[:,:n] if k in ['d1','d2','weights','alt'] else x if k=='tickers' else x[:n]) for k,x in c.q.items()}
    v.dist=c.dist[:n]
    return v
def par(m):
    c=load_m(m)
    e=target(c,static('E14'))
    np.testing.assert_allclose(e,c.original,atol=1.e-12)
    one=target(c,static('Solo'))
    np.testing.assert_allclose(one,tape(c,np.ones(58,int))[0],atol=1.e-12)
    x=simulate(c,e,c.dist)
    c.ref=x.nav
    a=stats(x)
    print(m,a['cagr'],len(c.blocks),flush=True)
    return predictors(c)
def single(key):
    m,i=key;c=load_m(m)
    st,en=c.bound[i:i+2]
    v=trim(c,en)
    q=c.q;li=c.monthblocks[i][0].li[:2]
    ok=q['observed'][np.ix_([st,en],li)].all()
    diff=np.diff((q['O'][en,li]/q['O'][st,li])[::-1])[0] if ok else np.nan
    rows=[];masks={}
    for j,r in enumerate(POL):
        policy=static('E14');policy[i]=W[j]
        size=2 if j==0 else int(np.sum(W[j,1:]>0))
        if size not in masks:masks[size]=allowed(c,(desires(c,policy)>0).sum(axis=1))
        z=target(c,policy,mask=masks[size])
        np.testing.assert_allclose(z[:st],c.original[:st],rtol=0,atol=1.e-12)
        x=simulate(v,z[:en+1],v.dist)
        err=np.max(abs(x.nav[:st+1]-c.ref[:st+1]))
        assert err<1.e-6
        if j==0:assert np.max(abs(x.nav-c.ref[:en+1]))<1.e-6
        y=x.nav[st:]/x.nav[st]
        rows.append(dict(market=m,month=MOS[i],date=c.days[st],end=c.days[en],j=j,rule=r,
          days=en-st,raw_gap=diff,logret=np.log(y[-1]),floor=np.log(y.min()),simple=y[-1]-1,minimum=y.min()-1,
          mdd=(y/np.maximum.accumulate(y)-1).min(),orders=(x.i>=st).sum(),cost=x.fee[x.i>=st].sum()/x.nav[st],stops=x.l[st:en,8].sum(),
          blocked=x.l[st:en,11].sum(),stale=x.l[st:en,20].sum(),nav_error=x.err,prefix_error=err))
    return rows
def episodes():
    xs=sum([par(m) for m in M],[])
    save(xs,'segnali')
    jobs=[(m,i) for i in range(58) for m in M]
    with ProcessPoolExecutor(7) as pool:
        rows=[]
        for i,group in enumerate(pool.map(single,jobs,chunksize=1)):
            rows+=group
            if (i+1)%15==0: print('piani',i+1,flush=True)
        save(rows,'episodi')
if __name__=='__main__':episodes()
