"""Azioni USA, segnali M4 / M5, coppie M6 e calibrazione F7.

Riduzione alle sole teste usate da CAL_MEAN_DD0 di Perseo F29. Origini
giornaliere, M6 a espansione. Nessun addestramento sui sottopanieri.
"""
import hashlib
from collections import defaultdict
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata

W=[5,10,21,42,63,84,126,189,252]
LAMBDA=1/12
COST=.0017

def cum(a):return np.vstack([np.zeros((1,a.shape[1])),np.cumsum(a,axis=0,dtype=np.float64)])
def csum(a):return cum(np.where(np.isfinite(a),a,0.))
def win(a,lo,hi):return a[hi]-a[lo]
def fractional_top(y):
    # Fractional membership at the cutoff, exactly 10% mass even for ties.
    n=len(y);target=.1*n;cut=np.sort(y)[::-1][min(n-1,int(np.ceil(target))-1)];a=(y>cut).astype(float);eq=y==cut;a[eq]=(target-a.sum())/eq.sum();assert abs(a.sum()-target)<1e-8;return a

def stats(x,y):
    n=len(y);assert n>=10;z=x-x.mean(0);v=y-y.mean();t=fractional_top(y)-.1
    S=z.T@z/n;R=z.T@v/n;Q=z.T@t/n
    return S,R,Q,n


def features(dates, names, op, cl):
    bm=len(names)
    lex=np.argsort(np.argsort(names,kind='stable'),kind='stable')
    logc=np.log(np.where(cl>0,cl,np.nan));logo=np.log(np.where(op>0,op,np.nan));ro=np.diff(logo,axis=0,prepend=np.full((1,bm+1),np.nan));rc=np.diff(logc,axis=0,prepend=np.full((1,bm+1),np.nan));rb=ro[:,bm,None]
    ok=np.isfinite(ro)&np.isfinite(rb);x=np.where(ok,ro,0.);b=np.where(ok,rb,0.)
    # Rolling paired sufficient statistics for calibration and subsequent residual volatility.
    cc=cum(ok);cx=cum(x);cb=cum(b);cxx=cum(x*x);cbb=cum(b*b);cxb=cum(x*b);cn=cum(np.isfinite(rc));del x,b,ok
    def moments(lo,hi):
        n=win(cc,lo,hi);den=np.maximum(n,1);mx=win(cx,lo,hi)/den;mb=win(cb,lo,hi)/den;xx=np.maximum(0.,win(cxx,lo,hi)/den-mx*mx);bb=np.maximum(0.,win(cbb,lo,hi)/den-mb*mb);xb=win(cxb,lo,hi)/den-mx*mb
        return n,mx,mb,xx,bb,xb

    for j in range(253,len(dates)):
        k=j-1
        n,mx,mb,xx,bb,xb=moments(j-252,j-126)
        with np.errstate(divide='ignore',invalid='ignore'):
            beta=np.where((n>=100)&(bb*n>1e-12),xb/bb,np.nan);sig=np.sqrt(np.maximum(0.,xx-2*beta*xb+beta**2*bb));sig=np.where(sig>1e-9,sig,np.nan);alpha=mx-beta*mb;alpha_ctrl=np.sqrt(21)*alpha/sig
            n126,*_=moments(j-126,j);eligible=(n126>=100)&np.isfinite(ro[k])&np.isfinite(ro[k,bm])&np.isfinite(alpha_ctrl)
            for h in (5,21,63,126):eligible &= win(cc,j-h,j)>=np.ceil(.8*h)
            ss=[]
            for h in (5,63):
                _,_,_,vx,vb,cov=moments(j-h,j);sd=np.sqrt(np.maximum(0.,vx-2*beta*cov+beta**2*vb))/sig;ss.append(sd)
            vr=np.where((ss[0]>1e-12)&(ss[1]>1e-12),np.clip(np.log(ss[0]/ss[1]),-2,2),np.nan);eligible &= np.isfinite(vr)
            mom=np.column_stack([logc[k]-logc[k-h] for h in W]);eligible &= np.isfinite(mom).all(1)
            for h in W:eligible &= win(cn,j-h,j)>=np.ceil(.8*h)

        ids=np.flatnonzero(eligible[:bm])
        ids=ids[np.argsort(lex[ids])]
        nids=len(ids)
        if nids<10:
            continue
        mr=rankdata(mom[ids],axis=0,method='average')/nids-.5;X=np.column_stack([np.ones(nids),mr,mr*mr]);logs=np.log(sig[ids]);e=logs-X@np.linalg.lstsq(X,logs,rcond=None)[0];sd=e.std()
        if sd>1e-10:e/=sd
        else:e=np.zeros(nids)
        ranked=rankdata(np.column_stack([beta[ids],alpha_ctrl[ids],vr[ids]]),axis=0)/nids-.5
        f=np.column_stack([ranked,e,mr[:,W.index(21)]]);assert np.isfinite(f).all()

        y=logo[j+21,ids]-logo[j,ids] if j+21<len(dates) else np.full(nids,np.nan)
        yield j,ids,f,y


def train(days):
    # Obiettivo M5 D_LIST, partizione esatta delle coppie giornaliere.
    X=[]; targets=[]; w=[]; gram=np.zeros((5,5)); gram_top=gram.copy()
    rhs=np.zeros(5); rhs_top=rhs.copy(); fac=0.
    for month in days:
        for x,y in month:
            S,R,Q,n=stats(x,y)
            wt=1./(len(days)*len(month))
            X.append(x-x.mean(0))
            w.append(wt)
            factor=n/(n-1)
            gram+=wt*S*factor
            rhs+=wt*R*factor
            fac+=wt*factor
            gram_top+=wt*S
            rhs_top+=wt*Q
            cut=np.sort(y)[-2]
            target=(y>cut).astype(float)
            target[y==cut]=(2-target.sum())/np.sum(y==cut)
            targets.append(target)
    R=np.linalg.solve(gram/fac+np.eye(5)*LAMBDA,rhs/fac)
    Q=np.linalg.solve(gram_top+np.eye(5)*LAMBDA,rhs_top)
    sizes=np.array([len(x) for x in X])
    start=np.cumsum(sizes)-sizes
    wt=np.array(w)
    wrows=np.repeat(wt,sizes)
    X=np.vstack(X)
    target=np.concatenate(targets)

    def loss(b):
        scores=X@b
        maxima=np.maximum.reduceat(scores,start)
        r=np.exp(scores-np.repeat(maxima,sizes))
        s=np.add.reduceat(r,start)
        z=.5*(s*s-np.add.reduceat(r*r,start))
        if (z<=0).any():
            raise ValueError('Partizione numericamente nulla')
        p=r*(np.repeat(s,sizes)-r)/np.repeat(z,sizes)
        value=wt@(np.log(z)+2*maxima)-(wrows*target)@scores
        grad=X.T@(wrows*(p-target))
        return value+.5*LAMBDA*(b@b),grad+LAMBDA*b

    opt=minimize(loss,np.zeros(5),jac=True,method='L-BFGS-B',
                 options=dict(maxiter=60,ftol=1e-10,gtol=1e-6,maxls=40))
    if not opt.success:
        raise ArithmeticError(opt.message)
    return np.column_stack([opt.x,R,Q])


def parents(dates,names,op,cl,plans):
    # Il mese di origine è usabile solo dopo la maturazione del suo
    # ultimo giorno + 21 sedute, prima del primo giorno del mese attuale.
    months=dates.to_period('M')
    first=~months.duplicated()
    last={months[j]:j for j in np.flatnonzero(~months.duplicated(keep='last'))}
    history=defaultdict(list)
    complete=set()
    out={}
    for j,ids,f,y in features(dates,names,op,cl):
        month=months[j]
        if j in plans:
            mature=sorted(m for m in complete if last[m]+21 < j-1)
            if len(mature)>=6 and mature[-1]-5==mature[-6]:
                B=train([history[m] for m in mature[-6:]])
                score=(f-f.mean(0))@B
                score[:,2]+=.1
                out[j]=(ids,np.column_stack([score,f[:,[4,1,3]]]),last[mature[-1]]+21)
        good=np.isfinite(y)
        if good.sum()>=10:
            history[month].append((f[good],y[good]))
            if first[j]:
                complete.add(month)
    return out


def pairpath(o,a,b):
    v=o/o[0]
    w=.5*(v[:,a]+v[:,b])
    dd=1-np.min(w/np.maximum.accumulate(w,axis=0),axis=0)
    return np.log(w[-1]),np.diff(np.log(w),axis=0).std(axis=0,ddof=1),dd


def pairs(dt,j,end,names,op,anchor,parent):
    ids,features,expiry=parent
    assert expiry<j-1
    past=op[j-64:j,ids]
    valid=np.isfinite(past).all(0)&(past>0).all(0)
    ids=ids[valid]
    f=features[valid]
    if len(ids)<10 or not set(anchor)<=set(ids):
        return
    non=np.flatnonzero(~np.isin(ids,anchor))
    L,R=[non[np.argsort(-f[non,k],kind='stable')[:8]] for k in (0,1)]
    seed=int.from_bytes(hashlib.sha256(f'M6|USA|{dt.date()}'.encode()).digest()[:8],'little')
    rng=np.random.default_rng(seed)
    P=[]
    avail=non.copy()
    ranks=rankdata(f,axis=0)/len(f)
    for t in L:
        nearest=np.argsort(abs(ranks[avail,5]-ranks[t,5]),kind='stable')[:5]
        pos=nearest[int(rng.integers(len(nearest)))]
        P.append(avail[pos])
        avail=np.delete(avail,pos)
    union=np.unique(np.r_[L,R,np.flatnonzero(np.isin(ids,anchor))])
    pool=np.unique(np.r_[union,P])
    a,b=np.triu_indices(len(pool),1)
    A,B=ids[pool[a]],ids[pool[b]]
    mask=np.isin(pool[a],union)&np.isin(pool[b],union)
    common=np.isin(A,anchor).astype(int)+np.isin(B,anchor).astype(int)
    base=np.flatnonzero(common==2).item()
    past=op[j-64:j,ids[pool]]
    x=np.diff(np.log(past),axis=0)
    x=x-x.mean(0)
    std=x.std(0)
    corr=np.where((std[a]>1e-12)&(std[b]>1e-12),
                  (x[:,a]*x[:,b]).mean(0)/(std[a]*std[b]),0.)
    r=ranks[pool]
    ret,sd,dd=pairpath(past,a,b)
    # list, ridge, top, momentum, alpha, risk, ridgegap, pastret, corr, paststd, pastdd
    X=np.column_stack([.5*(r[a]+r[b]),abs(r[a,1]-r[b,1]),ret/.04,corr,sd/.02,dd/.1])
    X-=X[base].copy()
    y=np.full((len(X),2),np.nan)
    if end is not None:
        ret,_,dd=pairpath(op[j:end+1,ids[pool]],a,b)
        y=np.column_stack([ret-ret[base],dd-dd[base]])
    return X,y,A,B,mask&(common==1)


def propose(dates,names,op,cal,anchors,parents,masks):
    # Si memorizzano solo dati di addestramento aggregati per piano.
    train_rows=[]
    hist=[[] for _ in masks]
    swaps={}
    log=[]
    previous=set()
    for i,j in enumerate(cal):
        anchor=anchors.get(j,())
        prev=previous
        previous=set(anchor)
        end=cal[i+1] if i+1<len(cal) else None
        if not anchor or j not in parents:
            continue
        row=pairs(dates[j],j,end,names,op,anchor,parents[j])
        if row is None:
            continue
        X,y,A,B,possible=row
        mature=[(S,T) for expiry,S,T in train_rows if expiry<j-1]
        ids=[np.arange(9),np.array([9,10,8,5])]
        if len(mature)>=12:
            s,t=map(lambda z:np.mean(z,axis=0),zip(*mature))
            pred=[]
            for k,cols in enumerate(ids):
                b=np.linalg.solve(s[np.ix_(cols,cols)]+np.eye(len(cols))*LAMBDA,t[cols,k])
                pred.append(X[:,cols]@b)
            pr,dd=pred
            cost=COST*np.array([len({a,b}-prev)-len(set(anchor)-prev) for a,b in zip(A,B)])
            value=pr-cost
            candidates=np.flatnonzero(possible&(dd<=1e-12)&(value>1e-12))
            order=candidates[np.argsort(-value[candidates],kind='stable')]
            for replica,mask in enumerate(masks):
                if not mask[list(anchor)].all():
                    continue
                q=order[mask[A[order]]&mask[B[order]]]
                if not len(q):
                    continue
                k=q[0]
                z=[(v,u) for expiry,v,u in hist[replica] if expiry<j-1]
                adj=prob=np.nan
                if len(z)>=12:
                    v,u=np.array(z).T
                    adj=value[k]+(u-v).mean()
                    prob=(1+(u>0).sum())/(2+len(u))
                    if adj>0 and prob>.5:
                        keep=next(iter(set(anchor)&{A[k],B[k]}))
                        added=next(iter({A[k],B[k]}-{keep}))
                        swaps[replica,j]=tuple(x if x==keep else added for x in anchor)
                log.append(dict(replica=replica,date=dates[j],known=dates[j-1],m6_n=len(mature),
                                last_m45=dates[parents[j][2]],
                                last_m6=dates[max(e for e,*_ in train_rows if e<j-1)],
                                f7_n=len(z),pred=value[k],mean=adj,prob=prob,passed=(replica,j) in swaps))
                if end is not None and np.isfinite(y[k,0]):
                    hist[replica].append((end,value[k],y[k,0]-cost[k]))
        valid=np.isfinite(y).all(1)
        if end is not None and valid.any():
            x=X[valid]
            train_rows.append((end,(x.T@x)/len(x),(x.T@y[valid])/len(x)))
    return swaps,log
