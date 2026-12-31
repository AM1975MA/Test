"""X1. Lo stato di una fonte viene aggiornato prima delle difese individuali e degli ordini."""
import numpy as np
from math import floor
def campi(e):
    op,ok,vol=e['op'],e['ok'],e['vol']
    valid=ok & (op>0)&np.isfinite(op)
    turn=np.where(valid & (vol>0)&np.isfinite(vol),op*vol,0.)
    r=np.full_like(op,np.nan)
    with np.errstate(all='ignore'):
        r[1:]=np.where(valid[:-1]&valid[1:],(op[1:]+e['div'][1:])/op[:-1]-1,np.nan)
    # La riga h termina a h-1. Richieste 21 sedute intere, mancanti a zero.
    cs=np.vstack((np.zeros((1,op.shape[1])),turn.cumsum(axis=0)))
    adv=np.zeros_like(op)
    adv[21:]=(cs[21:-1]-cs[:-22])/21
    return r,adv
def quattro(piani,mo,N):
    ids,w,q=piani['FULL']
    out=[];last=None;mix={}
    for h in range(len(w)):
        pair=tuple(int(j) for j,x in zip(ids[h],w[h]) if j<N and x>0)
        if h in mo or pair!=last:
            a=np.zeros(N+2)
            for g,(js,xs,qs) in piani.items():
                if g!='FULL':
                    np.add.at(a,js[h],xs[h]*qs[h,0])
            pick=np.argsort(-a[:N],kind='stable')[:4]
            mix={int(j):a[j]/a[pick].sum() for j in pick if a[j]>0}
            last=pair
        out.append(mix)
    return out
class Regola:
    def __init__(self,nome,e,candidati,r,adv,mix=None):
        self.nome=nome;self.pc=e['pc'];self.med=e['med'];self.bm=int(e['bm'])
        self.membri=candidati;self.r=r;self.adv=adv;self.mix=mix
        self.fissi={};self.eventi=[];self.conta=0
    def candidato(self,h,k,tar,j,extra):
        if self.nome=='I':return self.bm,None
        if self.nome=='C' or h<64:return -1,None
        a=self.adv[h];med=self.med[k];p=self.pc[k]
        buoni=self.membri & (a>=1e6)&(p>0)&np.isfinite(p)&(med>0)&(np.floor(.01*med)*p>=extra)
        buoni[list(tar)+[self.bm]]=False
        idx=np.flatnonzero(buoni)
        if not len(idx):return -1,None
        past=self.r[h-63:h]
        y=past[:,j]
        if not np.isfinite(y).all() or np.dot(y,y)<=0:return -1,None
        d=np.sum((past[:,idx]-y[:,None])**2,axis=0)/np.dot(y,y)
        d[~np.isfinite(d)]=np.inf
        i=d.argmin()
        return (int(idx[i]) if d[i]<=.50 else -1),float(d[i]) if np.isfinite(d[i]) else None
    def __call__(self,tar,k,h,cash,pos,wh):
        if self.nome=='D':
            return {j:x*sum(tar.values()) for j,x in self.mix[h].items() if sum(tar.values())>0}
        self.fissi={j:v for j,v in self.fissi.items() if j in tar}
        out={};pc=self.pc[k]
        for j,x in tar.items():
            if j==self.bm:out[j]=out.get(j,0.)+x;continue
            if j not in self.fissi:
                self.conta+=1
                val=cash+sum(num*pc[i] for i,num in pos.items())
                costo=.95*val*x*wh
                v=self.med[k,j]
                liquid=5*floor(.01*v)*pc[j] if v>0 and pc[j]>0 else 0.
                if not np.isfinite(costo) or costo<=0:
                    raise AssertionError('valutazione iniziale non disponibile')
                quota=min(1.,liquid/costo)
                alt,errore=self.candidato(h,k,tar,j,costo*(1-quota)) if quota<1 else (-1,None)
                self.fissi[j]=(quota,alt)
                self.eventi.append((k,h,j,costo,liquid,quota,alt,errore))
            quota,alt=self.fissi[j]
            if quota>0:out[j]=out.get(j,0.)+x*quota
            if alt>=0:out[alt]=out.get(alt,0.)+x*(1-quota)
        assert sum(out.values())<=sum(tar.values())+1.e-10
        return out
