from pathlib import Path
import numpy as np,pandas as pd
D=Path('et162')
rng=np.random.default_rng(162)
cov=[];scores=[];ci=[];segs=[];parts=[];daily=[]
def metrics(p,y,b):
 a=p>0;z=y>0
 tp=(a&z).sum();fp=(a&~z).sum();tn=(~a&~z).sum();fn=(~a&z).sum()
 loss=np.mean((p-y)**2);base=np.mean((b-y)**2)
 return dict(n=len(p),TP=tp,FP=fp,TN=tn,FN=fn,BA=.5*(tp/(tp+fn)+tn/(tn+fp)),precision=tp/(tp+fp) if a.any() else np.nan,rmse=np.sqrt(loss),base=np.sqrt(base),skill=1-loss/base,corr=np.corrcoef(p,y)[0,1] if p.std()>1e-12 else np.nan)
def run(m):
 z=dict(np.load(D/(m+'.npz')))
 dates=z['dates'];ds,first,g=np.unique(dates,return_index=True,return_inverse=True)
 y=z['Y'];M=z['M'];B=z['beta'];P=dict(zip(z['models'],z['p'].T));R=z['R'].astype(float)
 main=dates<'2026-10';ok=main&np.isfinite(y);n=(ds<'2026-10').sum()
 common=main&np.isfinite(R[:,3]);e=y-B*M
 def count(a):return np.bincount(g,weights=a)
 def mean(a,u):return count(np.where(u,a,0))/np.maximum(count(u),1)
 def ic(p,x,u):
    a=np.where(u,p-mean(p,u)[g],0);b=np.where(u,x-mean(x,u)[g],0)
    den=np.sqrt(count(a*a)*count(b*b));v=den>1e-14
    return (count(a*b)[v]/den[v]).mean() if v.any() else np.nan
 share=M[ok].var()/y[ok].var()
 assert np.isclose(share+(y-M)[ok].var()/y[ok].var(),1)
 cov.append(dict(m=m,n=main.sum(),valid=ok.sum(),n20=common.sum(),days=n,tickers=len(set(z['j'][main])),between=share,within=1-share,beta_fallback=(~z['valid'][main]).sum(),beta_r2=1-e[ok].var()/y[ok].var()))
 u=first[:n]
 parts.append(dict(m=m,target='market',**metrics(z['mp'][u],M[u],z['mh'][u])))
 parts.append(dict(m=m,target='specific',IC=ic(z['sp'],e,ok),**metrics(z['sp'][ok],e[ok],z['sh'][ok])))
 parts.append(dict(m=m,target='unit_resid',IC=ic(P['unit']-z['mp'],y-M,ok),**metrics((P['unit']-z['mp'])[ok],(y-M)[ok],np.zeros(ok.sum()))))
 for k,p in P.items():
    for scope,w in [('all',ok),('renew',ok&z['renew']),('other',ok&~z['renew']),('known',ok&z['valid']),('oct',~main&np.isfinite(y))]+[(t,ok&(dates.astype('U4')==t)) for t in ['2024','2025','2026']]:
        scores.append(dict(m=m,scope=scope,model=k,IC=ic(p,y,w),**metrics(p[w],y[w],P['history'][w])))
 idx=((rng.integers(n,size=(5000,(n+41)//42,1))+np.arange(42))%n).reshape(5000,-1)[:,:n]
 weights=np.stack([np.bincount(r,minlength=n) for r in idx])
 def boot(p):
    def total(a):return weights@count(a&ok)[:n]
    return .5*(total((p>0)&(y>0))/total(y>0)+total((p<=0)&(y<=0))/total(y<=0))
 def ba(p):return metrics(p[ok],y[ok],P['history'][ok])['BA']
 joint=boot(P['joint'])
 for ref in ['ET161','half','unit','stable']:
    primary=ref in ['ET161','half']
    db=joint-(.5 if ref=='half' else boot(P[ref]))
    delta=ba(P['joint'])-(.5 if ref=='half' else ba(P[ref]))
    alpha=.025/6 if primary else .025
    ci.append(dict(m=m,ref=ref,primary=primary,delta=delta,lo=np.quantile(db,alpha),hi=np.quantile(db,1-alpha)))
 vol=z['vol']
 def rank(x,method,ascending=True):return pd.Series(x).groupby(g).rank(method=method,ascending=ascending).to_numpy()
 bins=np.nan_to_num(np.ceil(10*rank(vol,'average')/np.maximum(count(np.isfinite(vol))[g],1))).astype(int)
 groups=g*11+bins
 for k in ['ET161','joint','unit','stable']:
    p=P[k];top=rank(p,'first',False)<=np.ceil(np.bincount(g)[g]/10)
    s=common&top
    for j in range(4):
        r=R[:,0] if j==0 else (1+R[:,j])/(1+R[:,j-1])-1
        ref=np.bincount(groups,weights=np.where(common,r,0))/np.maximum(np.bincount(groups,weights=common),1)
        ret=mean(r,s)[:n];adj=ret-mean(ref[groups],s)[:n];raw=ret-mean(r,common)[:n]
        usable=count(s)[:n]>0
        ret[~usable]=np.nan;adj[~usable]=np.nan;raw[~usable]=np.nan
        lo,hi=np.quantile(weights@np.nan_to_num(adj)/(weights@usable),[.025,.975])
        calendar=np.isin(ds[:n],dates[z['renew']])
        segs.append(dict(m=m,model=k,block=j+1,valid=s.sum(),chosen=(top&main).sum(),days=int(usable.sum()),adj=np.nanmean(adj),lo=lo,hi=hi,raw=np.nanmean(raw),renew=np.nanmean(adj[calendar]),other=np.nanmean(adj[~calendar]),IC=ic(p,r,common)))
        daily.append(pd.DataFrame(dict(m=m,model=k,date=ds[:n],block=j+1,ret=ret,adj=adj,raw=raw)))
for m in ['USA','EU','TR']:run(m)
for name,l in [('coverage',cov),('scores',scores),('intervals',ci),('segments',segs),('parts',parts),('daily',pd.concat(daily))]:
 pd.DataFrame(l).to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
