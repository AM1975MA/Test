"""F24. Cross-section per data, regressione relativa e selezione progressiva delle penalità."""
import numpy as np
from functools import lru_cache
from scipy.stats import rankdata
COST=np.array([.0034,.0034,.0064,.0064])
NVAR=18

def pesi(fam):
    _,ix,c=np.unique(fam,return_inverse=True,return_counts=True)
    wt=1./c[ix]
    return wt/wt.sum()

class Pannello:
    def __init__(self,e,groups):
        self.e=e;self.family,self.tab=groups
        self.n,self.nc=e['op'].shape
        self.bm=int(e['bm']);self.mo=e['mo']
        self.good=e['ok'] & (e['op']>0) & np.isfinite(e['op'])
        self.dividendi=e['div'].cumsum(0)
        self.train=np.sort(np.r_[self.mo[:-1],self.mo[:-1]+10])
        self.train=self.train[self.train>=64]
        self.days=e['days']
    def membri(self,g):
        return np.ones(self.nc,bool) if g=='FULL' else self.tab[g].to_numpy(bool)
    @lru_cache(maxsize=600)
    def x(self,h):
        assert h>=64
        e=self.e
        valid=self.good[h-64:h].all(0)&(e['med'][h]>0)&(e['pc'][h]>0)
        op=e['op'][h-64:h]
        a=np.where(self.good[h-64:h],op,1.)
        delta=np.diff(np.log(a),axis=0)
        r1,r5,r21,r63=[a[-1]/a[-k-1]-1 for k in (1,5,21,63)]
        trend=delta[-21:];vol=trend.std(0)
        m=r21[self.bm] if self.good[h-22:h,self.bm].all() else 0.
        v=e['med'][h]*e['pc'][h]
        capacity=np.nan_to_num(v,nan=0.).clip(0)
        X=np.array([r1/.02,r5/.04,r21/.08,r63/.15,(r5-r21*5/21)/.04,
              (r21-r63/3)/.08,vol/.02,delta.std(0)/.02,
              (a[-1]/a[-21:].max(0)-1)/.08,(a[-1]/a.max(0)-1)/.15,
              trend.sum(0)/(np.abs(trend).sum(0)+1e-8),2*(trend>0).mean(0)-1,
              np.log10(1+capacity/5000)-2,5000/(capacity*.1+1.),5000/(capacity*.01+1.),
              (r21/.08)*np.clip(m/.05,-2,2),(r5/.04)*np.clip(m/.05,-2,2),
              np.minimum(0.,trend).std(0)/.015]).T.clip(-3,3)
        assert X.shape==(self.nc,NVAR) and np.isfinite(X).all()
        return valid,X,r5,r21
    @lru_cache(maxsize=600)
    def y(self,h):
        # Valori osservati dopo il piano. I saldi effettivi vengono ricostruiti separatamente.
        y=np.full((self.nc,5),np.nan);raw=np.full((self.nc,2),np.nan)
        e=self.e
        for l in range(2):
            k=h+l+1;end=k+21
            if end>=self.n:continue
            ii=np.flatnonzero(self.good[k]&self.good[end])
            price=e['op'][k,ii]
            ret=(e['op'][end,ii]+self.dividendi[end,ii]-self.dividendi[k,ii])/price-1
            raw[ii,l]=ret
            if l==0:y[ii,4]=(ret>=.10)
            cap=np.nan_to_num(np.minimum(e['med'][k,ii],e['vol'][k,ii]),nan=0.).clip(0)
            for j,part in ((l,.1),(l+2,.01)):
                fill=np.minimum(1.,np.floor(part*cap)*price/5000.)
                y[ii,j]=(ret-COST[j])*fill
        return y,raw
    def prepara(self,g):
        mask=self.membri(g);mask[self.bm]=False
        moments=[];points=[]
        for h in self.train:
            valid,x,*_=self.x(h);y,_=self.y(h)
            ix=np.flatnonzero(valid&mask)
            if len(ix)<3:continue
            known=np.isfinite(y[ix]).all(1);J=ix[known]
            if len(J)<3:continue
            # Solo per le etichette mature e per la misura degli esiti. La previsione precede il filtro.
            w=pesi(self.family[J]);X=x[J]-w@x[J];Y=y[J].copy()
            Y[:,:4]=Y[:,:4].clip(-.5,.5)
            mu=w@Y;Y-=mu
            moments.append((X.T@(w[:,None]*X),X.T@(w[:,None]*Y),mu))
            points.append((h,ix,known))
        return points,tuple(map(np.stack,zip(*moments)))
    def fit(self,g,cut=82,save=True):
        points,moments=self.prepara(g)
        H=np.array([p[0] for p in points])
        U,V,M=moments
        coef=np.zeros((cut,3,NVAR,5));center=np.zeros((cut,3,5))
        choice=np.ones((cut,5),int);counts=np.zeros((cut,3),int)
        errors=np.full((len(H),3,5),np.nan)
        diagnostics=[];traces=[]
        for t,first in enumerate(self.mo[:cut]):
            tr=np.flatnonzero(H+2+21+5<=first)
            va=tr[np.isfinite(errors[tr,0,0])][-48:]
            counts[t]=len(tr),len(va),H[tr[-1]]+23 if len(tr) else -1
            if len(tr)<12:continue
            if len(va)>=8:choice[t]=errors[va].mean(0).argmin(0)
            for j,pen in enumerate([.1,1.,.1]):
                r=np.ones(len(tr)) if j<2 else np.exp2((H[tr]-first)/252)
                r/=r.sum()
                coef[t,j]=np.linalg.solve(np.einsum('i,ijk->jk',r,U[tr])+np.eye(NVAR)*pen,np.einsum('i,ijk->jk',r,V[tr]))
                center[t,j]=r@M[tr]
            for i in np.flatnonzero((H>=first)&(H<self.mo[t+1])):
                h,ix,known=points[i]
                assert first<=h and counts[t,2]+5<=first
                ww=pesi(self.family[ix]);X=self.x(h)[1][ix]
                pred=(X-ww@X)@coef[t]+center[t,:,None,:]
                pred[:,:,4]=pred[:,:,4].clip(0,1)
                J=ix[known];w=pesi(self.family[J]);Y=self.y(h)[0][J]
                predobs=pred[:,known,:]
                # Errore relativo sulle prime quattro uscite. Brier assoluto sulla quinta.
                err=predobs-Y[None,:,:]
                err[:,:,:4]-=np.einsum('i,jik->jk',w,err[:,:,:4])[:,None,:]
                errors[i]=np.einsum('i,jik->jk',w,err**2)
                if not save:continue
                pick=pred[choice[t],:,np.arange(5)].T
                a=pick[known,0];b=Y[:,0]
                u,v=rankdata(a),rankdata(b)
                ic=np.corrcoef(u,v)[0,1] if u.std()*v.std()>0 else 0.
                ref=center[t,choice[t,4],4]
                top=pick[:,4]>=np.quantile(pick[:,4],.9)
                best=int(np.argmax(pick[:,0]))
                diagnostics.append(dict(gruppo=g,h=h,data=str(self.days[h])[:10],t=t,n_train=len(tr),n_val=len(va),
                      candidati=len(ix),osservati=len(J),IC=ic,mse=errors[i,choice[t,0],0],mse_zero=w@((b-w@b)**2),
                      Brier=errors[i,choice[t,4],4],Brier_base=w@((Y[:,4]-ref)**2),
                      frequenza=Y[:,4].mean(),forti_alti=Y[top[known],4].sum(),alti=top[known].sum(),
                      primo=self.y(h)[0][ix[best],0]-w@b))
                if g=='FULL':traces.append(np.c_[np.full(len(ix),h),ix,pick])
        return dict(coef=coef,center=center,choice=choice,counts=counts),diagnostics,traces
    def verifica(self,g,model):
        # Ricalcolo su un pannello con la coda fisicamente eliminata, compresi gli stacchi.
        tests=[]
        for limit in [24,36,47,48,60,72]:
            k=self.mo[limit]
            e={j:self.e[j][:k+1] for j in ('op','ok','med','pc','div','vol')}
            e.update(bm=self.bm,days=self.days[:k+1],mo=self.mo[:limit+1])
            p=Pannello(e,(self.family,self.tab));m,_,_=p.fit(g,limit,False)
            for key,x in m.items():np.testing.assert_allclose(x,model[key][:limit],atol=1.e-10,rtol=0.)
            tests.append((limit,k,len(m['choice'])))
            p.x.cache_clear();p.y.cache_clear()
        return tests

def stime(p,g,model):
    mask=p.membri(g);mask[p.bm]=False
    @lru_cache(maxsize=180)
    def stima(h):
        t=np.searchsorted(p.mo,h,side='right')-1
        if model['counts'][t,0]<12:return None
        valid,x,r5,r21=p.x(h);M=valid&mask
        if M.sum()<3:return None
        w=pesi(p.family[M])
        pred=(x-w@x[M])@model['coef'][t]+model['center'][t,:,None,:]
        pred[:,:,4]=pred[:,:,4].clip(0,1)
        pick=pred[model['choice'][t],:,np.arange(5)].T
        return M,pick,pred[:,:,0],np.quantile(pick[M,4],.9),r5,r21
    return stima
