"""F25. Probabilità separate e ampiezze condizionate stimate solo sulle sezioni mature."""
import sys
sys.path[:0]=['f23','f24']
from stima24 import Pannello,pesi,NVAR
from collettivo import etichette
from criteri import G
import numpy as np,pandas as pd
from scipy.stats import rankdata
from functools import lru_cache
from pathlib import Path
P=NVAR+1
def prob(v):
    u=v.clip(0,1)
    return u/np.maximum(1.,u.sum(-1,keepdims=True))
def medie(x):
    return np.clip(x,[-.5,-.1,.1],[-.1,.1,.5])
def regress(H,b,pen,idx=None):
    if idx is None:idx=np.arange(P)
    a=np.zeros_like(b)
    if H[0,0]<1.e-10:return a
    a[idx]=np.linalg.solve(H[np.ix_(idx,idx)]+np.diag([0.]+[pen]*(len(idx)-1)),b[idx])
    return a
def segnale(x,B):
    p=prob(x@B[...,:2]);q=medie(x@B[...,2:5])
    score=.1*(p[...,1]-p[...,0])
    val=p[...,0]*q[...,0]+(1-p.sum(-1))*q[...,1]+p[...,1]*q[...,2]
    return p,q,score,val
def corr(a,b):
    if not (a.std()>1.e-12 and b.std()>1.e-12):return 0.
    return np.corrcoef(rankdata(a),rankdata(b))[0,1]
class P25(Pannello):
    def fit25(self,g,save=True):
        mask=self.membri(g);mask[self.bm]=False
        points=[];M=[]
        for h in self.train:
            if h+22>=self.n:continue
            valid,x,*_=self.x(h);ix=np.flatnonzero(valid&mask)
            y=self.y(h)[1][ix,0];obs=np.isfinite(y)
            J=ix[obs]
            if len(J)<3:continue
            r=y[obs].clip(-.5,.5);wt=pesi(self.family[J]);X=np.c_[np.ones(len(J)),x[J]]
            neg=(r<=-.1);pos=(r>=.1)
            cats=np.stack([neg,~(neg|pos),pos]).astype(float)
            parts=[]
            for row in cats:
                W=X.T*(row*wt)
                parts.append(np.c_[W@X,W@r])
            M.append(parts);points.append((h,ix))
        M=np.asarray(M);H=np.array([i[0] for i in points]);nt=len(self.mo)-1
        coef=np.zeros((nt,P,7));count=np.zeros((nt,3),int);picks=np.ones((nt,3),int)
        center=np.zeros((nt,3));errors=np.full((len(H),3,3),np.nan)
        di=[];traces=[]
        for t,first in enumerate(self.mo[:-1]):
            tr=np.flatnonzero(H+22+5<=first);va=tr[np.isfinite(errors[tr,0,0])][-48:]
            count[t]=len(tr),len(va),H[tr[-1]]+22 if len(tr) else -1
            if len(tr)<12:continue
            if len(va)>=8:picks[t]=errors[va].mean(0).argmin(0)
            spec=np.zeros((3,P,7))
            for j,pen in enumerate([.1,1.,.1]):
                w=np.ones(len(tr)) if j!=2 else np.exp2((H[tr]-first)/252)
                A=np.einsum('i,ijkl->jkl',w/w.sum(),M[tr])
                T=A.sum(0);Z=A[[0,2],:,0].T
                if j==0:center[t]=Z[0,0],Z[0,1],T[0,-1]
                spec[j,:,:2]=regress(T[:,:P],Z,pen)
                spec[j,:,5:]=regress(T[:,:P],Z,pen,np.array([0,7,8]))
                for l,cls in enumerate(A):
                    spec[j,:,l+2]=regress(cls[:,:P],cls[:,-1],pen)
            a,b,c=picks[t]
            coef[t]=np.c_[spec[a,:,:2],spec[b,:,2:5],spec[c,:,5:]]
            for i in np.flatnonzero((H>=first)&(H<self.mo[t+1])):
                h,ix=points[i];X=np.c_[np.ones(len(ix)),self.x(h)[1][ix]]
                y=self.y(h)[1][ix,0];obs=np.isfinite(y)
                w=pesi(self.family[ix[obs]]);r=y[obs]
                z=np.c_[r<=-.10,r>=.10].astype(float)
                pp,mu,_,_=segnale(X,spec)
                pv=prob(X@spec[:,:,5:])
                # La colonna della probabilità è già selezionata sugli errori precedenti.
                mix=pp[a,:,0]*mu[:,:,0]+(1-pp[a].sum(1))*mu[:,:,1]+pp[a,:,1]*mu[:,:,2]
                errors[i,:,0]=((pp[:,obs]-z)**2).sum(2)@w
                errors[i,:,1]=((mix[:,obs]-r)**2)@w
                errors[i,:,2]=((pv[:,obs]-z)**2).sum(2)@w
                if not save:continue
                pr,q,u,v=segnale(X,coef[t])
                np.testing.assert_allclose(v,mix[b],atol=1.e-10,rtol=0.)
                np.testing.assert_allclose(pr,pp[a],atol=1.e-10,rtol=0.)
                rec=dict(gruppo=g,h=h,data=str(self.days[h])[:10],candidati=len(ix),osservati=len(r),train=len(tr),val=len(va),
                       MSE_B=w@((r-v[obs])**2),MSE_A=w@((r-u[obs])**2),MSE_media=w@((r-center[t,2])**2),
                       IC_A=corr(r,u[obs]),IC_B=corr(r,v[obs]))
                for l,name in enumerate(('giu','su')):
                    for mod,pred in [('storico',center[t,l]),('modello',pr[obs,l]),('vol',pv[c,obs,l])]:
                        rec['brier_'+name+'_'+mod]=w@((z[:,l]-pred)**2)
                for name,score in [('tutti',np.ones(len(ix))),('A',u),('B',v),('vol',pv[c,:,1]-pv[c,:,0]),('su',pr[:,1])]:
                    high=(score>=np.quantile(score,.9))[obs]
                    for tag,values in [('giu',z[:,0]),('su',z[:,1]),('r',r)]:
                        rec[name+'_'+tag]=values[high].mean() if high.any() else np.nan
                di.append(rec)
                if g=='FULL':traces.append(np.c_[np.full(len(ix),h),ix,pr,q,u,v,pv[c]])
        return dict(coef=coef,pick=picks,count=count,media=center),di,traces
    def stime(self,g,model):
        mask=self.membri(g);mask[self.bm]=False
        @lru_cache(maxsize=130)
        def previsione(h):
            t=np.searchsorted(self.mo,h,side='right')-1
            if model['count'][t,0]<12:return None
            good,x,*_=self.x(h)
            pr,mu,a,b=segnale(np.c_[np.ones(self.nc),x],model['coef'][t])
            return good&mask,pr,a,b
        return previsione
def main(m):
    V=Path('sim25')/m;V.mkdir(parents=True,exist_ok=True)
    Q=Path('f25/risultati');Q.mkdir(parents=True,exist_ok=True)
    with np.load(f'sim8/{m}_mercato.npz') as z:e={k:z[k] for k in ('op','ok','med','pc','div','vol','days','mo','bm')}
    p=P25(e,etichette(m));ds=[]
    for g in G:
        mod,d,tr=p.fit25(g)
        if g=='FULL':
            for t in (24,36,47,48,60,72):
                sub={j:e[j][:p.mo[t]+1] for j in ('op','ok','med','pc','div','vol','days')}
                sub.update(bm=p.bm,mo=p.mo[:t+1])
                p0=P25(sub,(p.family,p.tab));other,_,_=p0.fit25(g,False)
                for k,v in other.items():np.testing.assert_allclose(v,mod[k][:t],atol=1.e-9,rtol=0.)
                p0.x.cache_clear();p0.y.cache_clear()
            np.savez_compressed(V/'previsioni.npz',righe=np.vstack(tr))
        ds+=d
        tmp=V/(g+'_fit.tmp.npz');np.savez_compressed(tmp,**mod);tmp.replace(V/(g+'_fit.npz'))
        print(m,g,len(d),flush=True)
    df=pd.DataFrame(ds);df.to_csv(V/'diagnosi.csv',index=False)
    df[df.gruppo=='FULL'].to_csv(Q/(m+'_segnale.csv'),index=False,float_format='%.10g')
if __name__=='__main__':main(sys.argv[1])
