"""F17. Previsioni sui cambi richiesti e selezione mensile. Benchmark e candidati continuano separatamente."""
import numpy as np
from criteri import tempo,mature,eta
from math import floor,ceil
V=list('ZMSABDVXYR')
SC=list('NCP')
NUOVE=V[1:]+SC
# Beneficio per euro di controvalore mosso, a quantità e prezzi di apertura ipotetici.
def variabili(e,H,Z):
    op=e['op'];med=e['med'];pc=e['pc'];bm=int(e['bm'])
    def impulse(v,h,r):
        return v[h-1]/v[h-1-r]-1 if h>r else 0.
    def calcola(h,k,prev,pos,target,rate,volume):
        delta=[(j,int(u-pos.get(j,0)),pc[k,j]) for j,u in target.items() if u!=pos.get(j,0)]
        gross=sum(abs(u)*p for j,u,p in delta)
        if not gross:return None
        changes=[];cost=rate*gross;cg=.0;entry=.0;leave=.0;index=.0;half=.0;ch=.0
        fav=impulse(H,h,21)>=.05
        for j,u,p in delta:
            val=u*p/gross
            cap=max(1,floor(med[k,j]*volume)) if med[k,j]>0 else 1
            cost+=ceil(abs(u)/cap)
            hu=abs(u)//2
            half+=hu*p;ch+=hu*p*rate+ceil(hu/cap)
            cg+=val
            if j==bm:index+=val
            if pos.get(j,0)==0:entry+=val
            if not target[j]:leave-=val
            changes.append((j,u,p,pos.get(j,0)))
        z=[1.,min(2.,gross/prev),cg,entry,leave,index,min(3.,100*cost/gross)]
        for r,scale in [(1,.02),(5,.04),(21,.08),(63,.15)]:
            v=0.
            for j,u,p in delta:
                if h<=r or not (op[h-1-r,j]>0 and op[h-1,j]>0):continue
                g=op[h-1,j]/op[h-1-r,j]-1
                if r==21 and not pos.get(j,0) and g>=.10:fav=True
                v+=(u*p/gross)*max(-3.,min(3.,g/scale))
            z.append(v)
        for v in H,Z:
            for r,scale in [(5,.04),(21,.08)]:z.append(max(-3.,min(3.,impulse(v,h,r)/scale)))
        return np.array(z),cost/gross,gross,half/gross,ch/gross,fav,changes
    return calcola
def finale(e,events):
    # Consuntivo. Chiusura a k+5. Se manca un prezzo della coppia, esito escluso.
    h,k,safe,x,c,turn=zip(*(r[:6] for r in events))
    y=np.full((len(events),2),np.nan)
    A=[];op=e['op'];div=e['div']
    for i,rec in enumerate(events):
        t=int(k[i]);u=t+5;profit=0.;valid=u<len(op)
        for j,d,p,old in rec[6]:
            A.append((i,j,d,p,old))
            if not valid:continue
            if not (op[t,j]>0 and op[u,j]>0 and e['ok'][t,j] and e['ok'][u,j]):valid=False;continue
            profit+=d*(op[u,j]-op[t,j]+div[t+1:u+1,j].sum())
        if valid:y[i]=profit/turn[i],float(profit/turn[i]>c[i])
    return dict(h=np.array(h),k=np.array(k),safe=np.array(safe,bool),x=np.stack(x),c=np.array(c),turn=np.array(turn),y=y,legs=np.array(A))
def train(a,mo):
    h,k,x,y=(a[k] for k in ('h','k','x','y'))
    M=len(mo)-1;n=len(h);D=x.shape[1];mature_end=k+5
    coeff=np.full((M,D,2),np.nan);sel=np.full((M,2),-1)
    count=np.zeros((M,3),int);sig=np.full(M,np.nan)
    cand=np.full((n,4,2),np.nan)
    pred=np.full((n,2),np.nan)
    for t,b in enumerate(mo[:-1]):
        past=np.flatnonzero((mature_end<=b-5)&np.isfinite(y[:,0]))
        val=past[np.isfinite(cand[past,0,0])][-60:]
        count[t]=len(past),len(val),mature_end[past[-1]] if len(past) else -1
        if len(past)<24:continue
        X,Y=x[past],y[past];assert mature_end[past].max()<=b-5
        bt=np.zeros((4,D,2));bt[0,0]=Y.mean(0)
        eye=np.eye(D);eye[0,0]=0
        for j,lam in [(1,100.),(2,10.),(3,30.)]:
            w=np.exp2((k[past]-b)/126.) if j==3 else np.ones(len(past))
            XX=(w[:,None]*X).T
            bt[j]=np.linalg.solve(XX@X+lam*eye,XX@Y)
        curr=(h>=b)&(h<mo[t+1])
        cand[curr]=np.einsum('nd,idk->nik',x[curr],bt)
        cand[curr,:,1]=np.clip(cand[curr,:,1],0,1)
        if len(val)<12:
            coeff[t]=bt.mean(0)
            sig[t]=max(.001,Y[:,0].std())
        else:
            loss=((cand[val]-y[val,None,:])**2).mean(0)
            sel[t]=(loss<=loss.min(0)+1e-12).argmax(0)
            for i in [0,1]:coeff[t,:,i]=bt[sel[t,i],:,i]
            sig[t]=max(.001,np.sqrt(loss[sel[t,0],0]))
        pred[curr]=x[curr]@coeff[t];pred[curr,1]=np.clip(pred[curr,1],0,1)
    return dict(coeff=coeff,sel=sel,count=count,sig=sig,cand=cand,pred=pred)
def vota(y,H,costs,times):
    R=np.diff(np.log(y[:,:,times]),axis=2).transpose(2,1,0)
    r=R[:,:,0];hr=np.diff(np.log(H[times]));forte=H[times[1:]]/H[times[:-1]]>=1.1
    neg=np.array([eta(v)[times[1:]]>=63 for v in y[0]]).T
    ordin=np.where(forte[:,None],0.,r+.5*np.minimum(0.,r)-.01*neg)
    util=ordin-2*forte[:,None]*np.maximum(0.,np.maximum(r[:,0],hr)[:,None]-r)
    res=[];log=[];ww=[]
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b);f=k[forte[k]]
        w0=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w0[k]=tempo(k)
        ok=((R[f]-R[f,:1,:]).sum(0)>=np.log(.99)-1e-12).all(1)
        score=w0[k]@util[k];gap=w0[k]@(costs[k,:1]-costs[k]);adj=score+.25*gap
        low=gap>1e-12;low[0]=True
        def pick(u,eligible=True):
            scores=np.where(eligible,u,-np.inf)
            if len(k)<12 or len(f)<2:return 0
            return np.flatnonzero(scores>=scores.max()-1.e-12)[0]
        res.append((pick(score),pick(adj,low),pick(adj,low&ok)))
        log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,len(f),score,gap,low,ok,low&ok]);ww.append(w0)
    return dict(scelte=np.array(res),voti=np.array(log),pesi=np.array(ww),costi=costs)
def commissioni(y,o,mo):
    fee=np.bincount(o['day'].astype(int),weights=o['fee'],minlength=len(y))
    return np.add.reduceat(fee,mo[:-1])/y[mo[:-1]]
