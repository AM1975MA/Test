from rischio import *
from scipy.optimize import minimize
def returns(c):
    month=[b for j,b in enumerate(c.blocks) if not j or c.blocks[j-1].mi!=b.mi]
    out=[]
    for b,end in zip(month,[a.k for a in month[1:]]+[c.n-1]):
        ok=c.q['observed'][b.k,b.li]&c.q['observed'][end,b.li]
        out.append(np.where(ok,c.q['O'][end,b.li]/c.q['O'][b.k,b.li]-1,np.nan))
    return np.array(out)
def training(A):
    Y=A-np.nanmean(A,axis=2,keepdims=True)
    bymonth=np.nanmean(Y,axis=0)
    signal=[]
    for i in range(24,58):
        past=bymonth[:i-1]
        mu=np.nanmean(past,axis=0)
        err=np.nanvar(past,axis=0,ddof=1)/np.isfinite(past).sum(0)
        signal.append(mu*mu**2/(mu**2+err))
    return np.array(signal)
def portfolio(c,b,mu,n):
    start=np.zeros(n);start[:2]=[b.w,1-b.w]
    s=b.cov[:n,:n]
    cov=s/(start@s@start)
    obj=mu[:n]/max(np.max(abs(mu[:n])),1.e-10)
    cons=[dict(type='eq',fun=lambda x:x.sum()-1,jac=lambda x:np.ones(n)),
          dict(type='ineq',fun=lambda x:1-x@cov@x,jac=lambda x:-2*cov@x)]
    sol=minimize(lambda x:-x@obj,start,jac=lambda x:-obj,method='SLSQP',bounds=[(0.,1.)]*n,
        constraints=cons,options=dict(ftol=1e-10,maxiter=300))
    ok=sol.success and sol.x@cov@sol.x<1+1e-7
    w=sol.x.copy() if ok else start
    w[w<1e-4]=0
    assert (w.sum()<=1+1e-10 and w@cov@w<=1+1e-6)
    return w,ok
def optimize(c,sig,n):
    ids=np.full((c.n,10),c.cash,int);ids[:,:2]=c.original_ids
    raw=np.zeros_like(c.q['O']);rows=[]
    for b in c.blocks:
        if b.mi<24:w=weights(2,b.w)
        else:
            w,ok=portfolio(c,b,sig[b.mi-24],n)
            rows.append(dict(market=c.m,date=c.days[b.k],month=dates[b.mi],maxK=n,success=ok,count=(w>0).sum(),material=(w>=.01).sum(),
              effective=1/(w@w),fav=w[0],other=w[1],rest=w[2:].sum(),names='|'.join(c.q['tickers'][b.li[:n]]),weights='|'.join(f'{v:.8f}' for v in w)))
        chosen=[j for j,v in zip(b.li,w) if v>0]
        ids[b.k:b.end]=c.cash;ids[b.k:b.end,:len(chosen)]=chosen
        raw[b.k:b.end,chosen]=w[w>0]
    ctx=copy.copy(c);ctx.ids=ids;ctx.c=NS(tape=raw,start=c.start)
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
    z=et.trail(ctx,True);t=raw*(~(z.visible&z.state))
    one=((t>0).sum(1)==1)&((raw>0).sum(1)>1)
    t[one]=np.minimum(.5,t[one]);t*=c.factor[:,None]
    t[:,c.cash]=1.-t.sum(1)
    k=next(b.k for b in c.blocks if b.mi==24)
    t[:k]=c.original[:k];t[-1]=c.original[-1]
    return t,rows
def attr(c):
    rows=[]
    for k in (1,2):
        t,_=tape(c,np.full(58,k))
        for mode in ('mensile','tutti','difese','integrale'):
            v=copy.copy(c); v.q=c.q.copy()
            if mode!='integrale':
                v.q['risk_mode']=c.q['risk_mode'].copy();v.q['risk_mode'][c.start:]=5
            z=t.copy()
            if mode in ('mensile','tutti'):
                v.q['g']=c.q['g'].copy();v.q['g'][c.start:]=1.
                for field in ['ud1','uneg']:
                    v.q[field]=c.q[field].copy();v.q[field][c.start-1:]=0.
                prev=-1
                for b in c.blocks:
                    if b.mi!=prev or mode=='tutti':
                        w=np.zeros(z.shape[1]);w[b.li[:k]]=weights(k,b.w);prev=b.mi
                    z[b.k:b.end]=w
            x=simulate(v,z,c.dist)
            rows.append(dict(market=c.m,step=mode,k=k,**stats(x),growth=monthly(x).sum()))
    return rows
def run(args):
    m,sig=args;c=setup(m);rows=[];piani=[];vals=[]
    for k in [2,10]:
        t,info=optimize(c,sig,k);piani+=info
        for sc in SC:
            x=simulate(c,t,c.dist,sc)
            rows.append(dict(market=m,maxK=k,scenario=sc,**stats(x,2024)))
            if sc=='base':vals.extend(dict(market=m,maxK=k,month=mo,logret=y) for mo,y in zip(dates[24:],monthly(x)[24:]))
    return rows,piani,vals,attr(c)
if __name__=='__main__':
    A=np.stack([returns(setup(m)) for m in M])
    sig=training(A)
    write([dict(market=m,month=mo,**{f'role{i+1}':v for i,v in enumerate(row)}) for m,p in zip(M,A) for mo,row in zip(dates,p)],'ruoli')
    write([dict(month=mo,**{f'role{i+1}':v for i,v in enumerate(row)}) for mo,row in zip(dates[24:],sig)],'stime_ruoli')
    with ProcessPoolExecutor(3) as pool:a=list(pool.map(run,[(m,sig) for m in M]))
    for j,key in enumerate(['liberi','liberi_piani','liberi_mesi','attribuzione']):write(sum([r[j] for r in a],[]),key)
