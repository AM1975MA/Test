"""W36. Input di chiusura fino a t-1. Gli esiti vengono calcolati alla maturazione."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,multiprocessing as mp
P=Path(__file__).resolve().parent
Q=P/'privato'
ROOT=P.parent
sys.path.insert(0,str(ROOT/'W35'))
from stima35 import prev,conto,aree,gruppi,H
from insieme35 import metric
def salva(name,rows,cols=None):
    pd.DataFrame(rows,columns=cols).to_csv(P/(name+'.csv'),index=False,float_format='%.11g')
# Y = rendimento, minimo relativo all'apertura iniziale in valore assoluto, ritorno al livello t-6,
# per quattro orizzonti. Poi vantaggi rispetto al mantenimento (metà, uscita, attesa, rientro).
scale=np.array([.025,.04,.055,.08]*2+[1.]*4+[.02,.04,.02,.025])
tau=np.tile([.1,.5,.9],4)
fee=.003+2/4750
def mercato(m):
    l,ap=prev.loadmarket(m)
    _,_,pc,_,_,med,_=conto.griglia(m,m=='TR')
    return l,ap,pc,med
def esiti(L,ap,t,k):
    assert t+21<len(ap)
    o=ap[t:t+22,k];a=o[1:]/o[0]-1
    r=a[np.array(H)-1].T
    depth=np.maximum(0,-np.minimum.accumulate(a,axis=0)[np.array(H)-1].T)
    c=L[t+64:t+85,k]
    rec=(np.maximum.accumulate(c,axis=0)[np.array(H)-1].T>=L[t+58,k,None])
    # Approssimazione a nozionale iniziale fisso, due costi sul capitale spostato e due ticket.
    d2,d5=r[:,0],r[:,1]
    cf=np.stack([-.5*d5-.0015-2/4750,-d5-fee,-.5*(d5-d2)-.0015-2/4750,-d2-fee],1)
    y=np.column_stack([r,depth,rec,cf])
    good=np.isfinite(y).all(1)&np.isfinite(c).all(0)&(o>0).all(0)
    return y,good
def features(L,pc,med,t,k):
    # esclude qualunque apertura del giorno, usa 64 chiusure
    c=L[t:t+64,k];ret=np.diff(c[-22:],axis=0)
    r2,r5,r21,r63=[c[-1]-c[-1-h] for h in (2,5,21,63)]
    vol=ret.std(0,ddof=1);dn=np.sqrt(np.minimum(ret,0).__pow__(2).mean(0))
    draw=c[-1]-c[-22:].max(0)
    cov=np.where(np.isfinite(ret),ret,np.nan)
    market=np.nanmedian(cov,axis=1)
    beta=np.mean((ret-ret.mean(0))*(market-market.mean())[:,None],0)/max(1e-6,market.var())
    price=pc[t,k];turn=med[t,k]*price
    clean=np.isfinite(r21)&np.isfinite(r5)
    broad=((r21[clean]>0).mean()-.5)*3
    x=np.stack([r2/.025,r5/.04,r21/.08,r63/.15,vol/.025,dn/.018,draw/.08,
                (r5-np.nanmedian(r5))/.04,beta/2,np.full(len(k),broad),
                np.full(len(k),np.nanmedian(r5)/.03),np.log1p(np.nan_to_num(turn,nan=0).clip(0)/4750)/6],1)
    ok=np.isfinite(x).all(1)&(price>0)
    x=np.column_stack([x,ret[-10:].T/.02]).clip(-4,4)
    x[~ok]=0
    return np.column_stack([np.ones(len(x)),x]),ok,r5,turn,price,ret,beta
class Adam:
    def __init__(self,w,lr):
        self.w=w;self.a=np.zeros_like(w);self.b=np.zeros_like(w);self.lr=lr;self.i=0
    def step(self,g):
        self.i+=1
        self.a=.9*self.a+.1*g;self.b=.999*self.b+.001*g*g
        self.w-=self.lr*np.sqrt(1-.999**self.i)/(1-.9**self.i)*self.a/(np.sqrt(self.b)+1.e-8)
def pin(e):
    return np.maximum(tau*e,(tau-1)*e)
class Fit:
    def __init__(self):
        rng=np.random.default_rng(180721)
        self.w=Adam(rng.normal(0,.15,(23,12)),.003)
        self.o=Adam(rng.normal(0,.06,(13,16)),.003)
        self.b=Adam(np.zeros((13,12)),.012)
        self.xx=np.zeros((13,13));self.xy=np.zeros((13,16))
        self.ql=[];self.err=[];self.last=-1;self.train=[];self.n=0
    def step(self,X,y,t):
        x=X[:,:13];n=len(x);Y=y/scale
        self.xx+=x.T@x/n;self.xy+=x.T@Y/n
        self.ql.append(np.quantile(y[:,:4],[.1,.5,.9],axis=0).T.ravel())
        self.last=t+21;self.n+=n
        qm=np.repeat(Y[:,:4],3,1)
        for step in range(4):
            h=np.tanh(X@self.w.w);v=h@self.o.w[1:]+self.o.w[0]
            delta=(v-Y).clip(-4,4)/n
            dw=X.T@((delta@self.o.w[1:].T)*(1-h*h))
            do=np.vstack([delta.sum(0),h.T@delta])
            self.w.step(dw+.003*self.w.w);self.o.step(do+.003*self.o.w)
            g=x.T@(((x@self.b.w)>qm).astype(float)-tau)/n
            g[1:]+=.013*self.b.w[1:]
            self.b.step(g)
            if step in (0,3):self.train.append(np.mean((v-Y)**2))
    def freeze(self):
        n=len(self.ql);pen=np.eye(13);pen[0,0]=0
        self.co=np.stack([np.linalg.solve(self.xx/n+pen*a,self.xy/n) for a in [.1,1.,10.]])
        self.mean=self.xy[0]/n*scale
        self.q0=np.mean(self.ql,axis=0)
        self.score=np.mean(self.err[-52:],axis=0) if self.err else np.full(10,np.nan)
        self.pick=[int(self.score[:4].argmin()),int(self.score[4:7].argmin()),int(self.score[7:].argmin())] if len(self.err)>=13 else [1,1,1]
    def predict(self,X):
        x=X[:,:13];r=x@self.co*scale
        nn=(np.tanh(X@self.w.w)@self.o.w[1:]+self.o.w[0])*scale
        q=np.sort((x@self.b.w*np.repeat(scale[:4],3)).reshape(len(X),4,3),axis=2).reshape(len(X),12)
        avg=np.broadcast_to(self.mean,nn.shape)
        qt=np.broadcast_to(self.q0,q.shape)
        return np.concatenate([r,avg[None],np.stack([avg,.5*(avg+nn),nn])]),np.stack([qt,.5*(qt+q),q])
def pair_risk(ret,j,beta):
    a=ret[:,j]
    if not np.isfinite(a).all() or a.std(0).min()<1.e-8:return np.zeros(7)
    rho=np.corrcoef(a.T)[0,1]
    down=np.minimum(a,0.)
    tail=(np.corrcoef(down.T)[0,1] if down.std(0).min()>1e-8 else 0.)
    cov=np.cov(a.T)
    return np.r_[rho,tail,beta[j],cov[0,0],cov[1,1],cov[0,1]]
def fit(z,bank,end,diagnosi=True):
    L,ap,pc,med=bank
    ids=z['BP_ids'][:end];k=np.flatnonzero(z['keep']);loc=np.full(len(z['keep'])+2,-1);loc[k]=np.arange(len(k))
    dates=pd.DatetimeIndex(z['dates'][:end]);weeks=np.r_[True,np.diff(dates.isocalendar().week.to_numpy(int))!=0]
    ix=np.flatnonzero(weeks|np.r_[True,(ids[1:]!=ids[:-1]).any(1)])
    mo=z['mo'][z['mo']<=end];assert mo[-1]==end
    tr=Fit();pending=[];log=[];tests=[];n=len(ix);i=0
    results=dict(ix=ix,pred=np.full((n,3,2,16),np.nan),quant=np.full((n,2,12),np.nan),nullq=np.full((n,12),np.nan),
                 aux=np.zeros((n,2,3)),rho=np.zeros((n,7)),alt=np.full(n,-1),altpred=np.full(n,np.nan))
    for st,en in zip(mo,mo[1:]):
        while pending and pending[0][0]+26<=st:
            t,full,ok,r5,pr=pending.pop(0)
            y,good=esiti(L,ap,t,k);ok=ok&good
            if ok.sum()<10:continue
            X=full[ok];y=y[ok]
            if pr is not None:
                r,q,sel=pr;r=r[:,ok];q=q[:,ok]
                e=(r-y)/scale;eq=pin(np.repeat(y[:,:4],3,1)-q)
                tr.err.append(np.r_[np.mean(e[:,:,12:]**2,axis=(1,2)),eq.mean((1,2))])
                # Errore per sezione, senza pesare di più le settimane più popolose
                if diagnosi:
                    mats=np.concatenate([r[[sel[0],4+sel[1],3,6]],r[[sel[0],4+sel[1]]].mean(0,keepdims=True)])
                    weak=r5[ok]<=np.log(.97)
                    for h in range(4):
                        o=3*h
                        mse=np.mean((mats[:,:,h]-y[:,h])**2,1)
                        mae=np.mean(abs(np.maximum(0,mats[:,:,h+4])-y[:,h+4]),1)
                        bri=np.mean((mats[:,weak,h+8].clip(0,1)-y[weak,h+8])**2,1) if weak.any() else np.full(5,np.nan)
                        zq=q[sel[2],:,o:o+3]
                        tests.append([t,H[h],len(y),weak.sum(),*mse,*mae,*bri,
                            eq[sel[2],:,o:o+3].mean(),eq[0,:,o:o+3].mean(),
                            ((y[:,h]>=zq[:,0])&(y[:,h]<=zq[:,2])).mean(),(y[:,h]<zq[:,0]).mean(),(y[:,h]>zq[:,2]).mean()])
            tr.step(X,y,t)
        fitted=len(tr.ql)>=26
        if fitted:
            tr.freeze();assert tr.last+5<=st
            log.append([st,tr.last,len(tr.ql),tr.n,min(52,len(tr.err)),*tr.pick,*tr.score,*np.array(tr.train).reshape(-1,2).mean(0)])
        for t in range(st,en):
            if i>=n or ix[i]!=t:continue
            j=loc[ids[t]];J=j.clip(min=0)
            X,ok,r5,turn,px,ret,beta=features(L,pc,med,t,k)
            if (j>=0).all():results['rho'][i]=pair_risk(ret,J,beta)
            results['aux'][i]=np.stack([r5[J],turn[J],px[J]],1)
            pr=None
            if fitted:
                r,q=tr.predict(X);pr=(r,q,tr.pick)
                use=(j>=0)&ok[J]
                results['pred'][i][:,use]=r[[tr.pick[0],4+tr.pick[1],3]][:,J[use]]
                results['quant'][i,use]=q[tr.pick[2],J[use]]
                results['nullq'][i]=tr.q0
                can=ok&(turn>=47500)&(px<=4750)&(k!=ids[t,0])&(k!=ids[t,1])
                # Classifica storica per cercare l'alternativa, valore netto stimato separatamente
                if can.any():
                    target=np.argmax(np.where(can,X[:,3]-.35*X[:,5],-np.inf))
                    results['alt'][i]=k[target]
                    results['altpred'][i]=r[tr.pick[0],target,1]
            if weeks[t]:pending.append((t,X,ok,r5,pr))
            i+=1
    assert i==n
    results['log']=np.array(log)
    if diagnosi:results['eval']=np.array(tests)
    return results
def job(pair):
    g,m=pair
    with np.load(prev.q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    end=z['mo'][-1];a=fit(z,bank[m],end)
    cut=z['mo'][44 if g.endswith('A') else 54]
    L,ap,pc,med=bank[m]
    z['BP_ids'][cut:]=-1
    b=fit(z,(L[:cut+63],ap[:cut],pc[:cut],med[:cut]),cut,False)
    for k,v in b.items():np.testing.assert_allclose(v,a[k][:len(v)],rtol=0,atol=1.e-11,equal_nan=True)
    np.savez_compressed(Q/f'fit_{g}_{m}.npz',**a)
    print(g,m,len(a['log']),int(a['log'][-1,3]),len(a['eval']),flush=True)
if __name__=='__main__':
    bank={m:mercato(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:pool.map(job,[(g,m) for g in (sys.argv[1:] or gruppi) for m in aree],chunksize=1)
