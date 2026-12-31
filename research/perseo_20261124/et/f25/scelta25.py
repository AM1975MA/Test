"""Una modifica al piano alla volta. I calcoli del candidato non vedono i dati dell'asta."""
import numpy as np
from functools import lru_cache
DUR=(5,10,21)
def calendario(base,w,nc):
    att=[{int(j):l for l,j in enumerate(ids) if j<nc and w[h,l]>0} for h,ids in enumerate(base)]
    nuovi=[sorted(set(u)-(set(att[h-1]) if h else set()),key=lambda j:(-w[h,u[j]],j)) for h,u in enumerate(att)]
    return att,nuovi
class Opportunita:
    def __init__(self,p,pred,base,w,cp,q):
        self.p=p;self.pred=pred;self.base=base;self.w=w;self.cp=cp;self.q=q
        self.bm=p.bm;self.att,self.nuovi=calendario(base,w,p.nc)
        self.pc=p.e['pc'];self.med=p.e['med']
    @lru_cache(maxsize=24)
    def storia(self,h):
        valid=self.p.good[h-64:h].all(0)
        x=np.diff(np.log(np.where(valid,self.p.e['op'][h-64:h],1.)),axis=0)
        x-=x.mean(0)
        var=np.einsum('ij,ij->j',x,x)/62
        return x,var,valid
    def confronto(self,h,k,pos,cash,gates,urgent,sc,forced=None):
        data=self.pred(h)
        if data is None or self.cp[h]<=0 or self.q[h,0]<=0:return None
        M,pr,sa,sb=data
        today=self.att[h];blocked=set(gates)|urgent|{self.bm}
        pc=self.pc[k];med=self.med[k]
        cap=cash+sum(q*pc[j] for j,q in pos.items())
        if not cap>0:return None
        if forced is None:
            b=next((j for j in self.nuovi[h] if j not in blocked and j not in pos and M[j] and pc[j]>0),None)
            if b is None:return None
            sales=[j for j in pos if j not in blocked and j not in today and pc[j]>0]
            if not sales:return None
            a=max(sales,key=lambda j:(pos[j]*pc[j],-j))
        else:
            b,a,cand=forced
            if b not in today or b in blocked or cand in blocked or cand in today or not M[b] or not M[cand]:return None
        f=min(1.,self.cp[h])*self.q[h,0];wt=.95*f*self.w[h,today[b]];amount=wt*cap
        if pc[b]>amount or not (pc[b]>0 and med[b]*sc[1]>=1):return None
        other={j:.95*f*self.w[h,i] for j,i in today.items() if j!=b}
        mate=next(iter(other),None)
        if self.q[h,1]>0:other[self.bm]=other.get(self.bm,0)+.95*self.q[h,1]
        if forced is None:
            qty=np.floor(np.divide(amount,pc,out=np.zeros_like(pc),where=pc>0))
            mask=M&(qty>=1)&(qty<=np.floor(.1*med))&(qty<=5*np.floor(.01*med))
            mask[list(blocked|set(today)|set(pos))]=False
            if M[a] and pc[a]<=amount:mask[a]=True
            ids=np.flatnonzero(mask)
        else:ids=np.array([cand])
        if len(ids)==0:return None
        # Tenere evita due lati oggi. Deviare su un terzo nome può richiedere due lati in più al rientro.
        holding=(ids==a) if forced is None else np.isin(ids,list(pos))
        extra=2*(1./cap+wt*sc[2]*1e-4)
        delta=np.where(holding,extra,-extra)
        A=wt*(sa[ids]-sa[b])+delta;B=wt*(sb[ids]-sb[b])+delta
        J=np.r_[ids,b];x,var,valid=self.storia(h)
        risk=np.zeros(len(J));rho=np.zeros(len(J));ok=True
        for o,wo in other.items():
            if not valid[o]:
                ok=False;break
            cov=(x[:,J].T@x[:,o])/62
            risk+=2*wt*wo*.9*cov
            if o==mate:
                rho=np.clip(cov/np.sqrt(var[o]*var[J]+1.e-24),-1,1)
        risk=21*(risk+wt*wt*var[J])
        gapvar=risk[:-1]-risk[-1]
        tariff=B-2*gapvar
        rc=(rho[:-1]>.85)&(rho[:-1]>rho[-1]+1.e-12)
        up=pr[ids,1]<pr[b,1]-.05
        C=np.where(ok&~rc&~up,tariff,-np.inf)
        def best(score):
            i=int(np.argmax(score));return int(ids[i]) if score[i]>.001 else b
        j=best(C);i=int(np.argmax(C))
        rec=dict(h=h,k=k,a=a,b=b,n=len(ids),A=best(A),B=best(B),C=j,
             topA=float(A.max()),topB=float(B.max()),topC=float(C.max()) if np.isfinite(C).any() else 0.,
             veto_rho=int(rc[B.argmax()]),veto_su=int(up[B.argmax()]),manca_storia=int(not ok),
             peso=wt,costo=extra,rho0=rho[-1],su0=pr[b,1],giu0=pr[b,0])
        if j!=b:
            rec.update(diffVar=gapvar[i],rho=rho[i],su=pr[j,1],giu=pr[j,0],vantaggio=B[i],mantenuto=int(j==a))
        return rec

def vettore(r):
    return np.clip([r['topC']/.01,r['vantaggio']/.01,r['diffVar']/.002,r['rho'],r['rho0'],
       r['mantenuto'],r['peso'],r['su0']/.05,r['giu0']/.05,(r['su']-r['su0'])/.05,
       (r['giu']-r['giu0'])/.05],-3,3)
def previsione(model,t,x):
    return np.r_[1.,x]@model['B'][t]
def decidi(r,modelli,t,lag,nome):
    if nome in 'ABC':return r[nome],21
    if r['C']==r['b']:return r['b'],0
    x=vettore(r);model=modelli[lag-1]
    if model['count'][t,0]<12:return r['b'],0
    pred=previsione(model,t,x)
    if nome=='D':return r['C'],DUR[np.argmax(pred)]
    if not all(mm['count'][t,0]>=12 for mm in modelli):return r['b'],0
    margins=np.vstack([previsione(mm,t,x)-np.maximum(.001,mm['se'][t]) for mm in modelli])
    vals=margins.min(0);i=np.argmax(vals)
    r.update(margine=vals[i],previsione=pred[i],durata_ipotizzata=DUR[i])
    return (r['C'],DUR[i]) if vals[i]>0 else (r['b'],0)

class Politica:
    def __init__(self,op,sc,nome,models,month,fixed=None):
        self.op=op;self.sc=sc;self.nome=nome;self.models=models;self.month=month
        self.fixed=fixed;self.events=[];self.live=None;self.checks=0
    def __call__(self,h,k,pos,cash,cost,gates,urgent):
        op=self.op;orig=op.base[h].copy();new=op.nuovi[h]
        if self.live is not None:
            r=self.live;b=r['b'];j=r['scelto'];period=h-r['h']
            motivo=None
            if period>=r['durata']:motivo='scadenza'
            elif new or b not in op.att[h] or j in op.att[h]:motivo='rinnovo'
            elif j in gates or j in urgent or b in gates or b in urgent or op.q[h,0]<=0:motivo='vincolo'
            elif self.nome in 'DEG' and period%5==0:
                self.checks+=1;r['riesami']+=1
                check=op.confronto(h,k,pos,cash,gates,urgent,self.sc,(b,r['a'],j))
                if not check or check['C']==b:motivo='riesame'
            if motivo:
                r['fine']=motivo;self.live=None
        if new and self.live is None:
            if self.fixed is not None:
                r0,dur=self.fixed
                if h!=r0['h']:return orig
                r=dict(r0);j=r['C']
            else:
                r=op.confronto(h,k,pos,cash,gates,urgent,self.sc)
                if r is None:return orig
                j,dur=decidi(r,self.models,self.month[h],self.sc[0],self.nome)
            r.update(scelto=j,durata=dur if j!=r['b'] else 0,sedute=0,riesami=0,fine='originale')
            self.events.append(r)
            if j!=r['b']:self.live=r;r['fine']='termine'
        if self.live is not None:
            r=self.live;orig[op.att[h][r['b']]]=r['scelto'];r['sedute']+=1
        return orig
