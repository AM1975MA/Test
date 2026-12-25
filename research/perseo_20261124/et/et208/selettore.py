"""ET208. Solo prezzi di chiusura, calendario TR, maschere ed etichette delle famiglie.
La direzione del tempo è unica. Non si caricano archivi di piani o rendimenti di conto.
"""
import os
for t in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[t]='1'
import sys,warnings,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
warnings.filterwarnings('ignore',category=RuntimeWarning)
F=Path('inputs/Perseo_F29/frozen'); R=Path('et208')
sys.path.insert(0,str(F/'project/u92'))
from bars import metadata
grid=[(s,a) for s in [0,1] for a in [.01,.1,1.]]
labels=['M','R','S','N'] # momentum, ridge, ridge settoriale, annidato
def rank(x):
    z=rankdata(x,nan_policy='omit')
    return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def ic(a,b):
    x=rank(a);y=rank(b)
    return x@y/np.sqrt((x@x)*(y@y))
def source(m,date=None,alter=False):
    a=np.load(F/'corrette'/f'{m}.npz');d=pd.DatetimeIndex(a['dates']);x=a['close'];names=a['names']
    if date:
        i=d.searchsorted(date,side='right')
        if alter:
            x[i:]=np.random.default_rng(108).lognormal(0,6,x[i:].shape)
        else:d=d[:i];x=x[:i]
    assert d.is_unique and d.is_monotonic_increasing
    return d,names,np.log(np.where(x>0,x,np.nan))
def features(x):
    r=np.diff(x[-127:],axis=0)
    valid=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
    z=[x[-1]-x[-1-j] for j in (5,21,63,126)]
    z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),
        np.nanmean(np.minimum(r,0)**2,0)**.5, np.nanmean(r[-63:]>0,0)]
    mom=z[2].copy()
    return valid,np.column_stack([rank(np.where(valid,v,np.nan)) for v in z]),mom
def united(d,h,x,u,v,y,sec,ib,jb,valid):
    # Finestre allineate solo per sedute già chiuse in entrambe le piazze.
    common,ii,jj=np.intersect1d(d[max(h-400,0):h],u[max(v-400,0):v],return_indices=True)
    ii+=max(0,h-400);jj+=max(0,v-400)
    assert ii[-1]<h and jj[-1]<v and len(ii)>=131
    i=ii[-253:][::-5][::-1];j=jj[-253:][::-5][::-1]
    a=np.diff(pd.DataFrame(x[max(0,h-400):h]).ffill().values[i-max(h-400,0)],axis=0)
    b=np.diff(pd.DataFrame(y[max(0,v-400):v]).ffill().values[j-max(v-400,0)],axis=0)
    a=a-a[:,ib,None]+b[:,jb,None]
    ok=valid&(np.isfinite(x[h-63:h]).mean(0)>=.9)
    au=a[-26:];bu=b[-26:,sec]
    aa=np.nan_to_num(au-np.nanmean(au,0));bb=np.nan_to_num(bu-np.nanmean(bu,0))
    corr=aa.T@bb/np.maximum(np.outer(np.linalg.norm(aa,axis=0),np.linalg.norm(bb,axis=0)),1e-14)
    corr[np.isfinite(au).sum(0)<20]=0
    which=np.argmax(corr,1);rho=np.maximum(0,corr.max(1))
    sector=[rank(np.where(valid,rho*(y[v-1,sec]-y[v-1-k,sec])[which],np.nan)) for k in (21,63)]
    return np.column_stack(sector),a,b,ok
def proxies(a,b,ok,leaders):
    out=[]
    for j in leaders:
        good=np.isfinite(b[:,j])[:,None]&np.isfinite(a)
        aa=np.where(good,a,np.nan);bb=np.where(good,b[:,j,None],np.nan)
        dx=aa-np.nanmean(aa,0);dy=bb-np.nanmean(bb,0)
        ref=np.nansum(dy**2,0)
        e=np.sqrt(np.nansum((dx-dy)**2,0)/ref)
        c=np.nansum(dx*dy,0)/np.sqrt(ref*np.nansum(dx**2,0))
        out.append((np.where(ok&(good.sum(0)>=26)&np.isfinite(e),e,np.inf),c))
    return out
def pick(order,p,masks,fam,eq):
    # Mask applied to local order and to tracking errors before choosing a substitute.
    out=np.full((len(masks),2),-1,int)
    if eq:
        for i,(e,c) in enumerate(p):
            lo=np.argsort(e,kind='stable')
            for z,m in enumerate(masks):
                elig=lo[m[lo]];j=elig[0]
                if e[j]<=.75 and c[j]>=.75 and e[j]!=e[elig[1]] and j not in out[z]:out[z,i]=j
    cf=[];top=[];nb=(out>=0).sum(1)
    for z,m in enumerate(masks):
        ls=order[m[order]];assert len(ls)>10
        for i in [0,1]:
            if out[z,i]<0:out[z,i]=ls[int(ls[0]==out[z,1-i])]
        a,b=out[z]; assert a!=b and m[a] and m[b]
        ft=set()
        for j in ls:
            ft.add(fam[j])
            if len(ft)==10:break
        cf.append(fam[a] in ft and fam[b] in ft);top.append(ls[:10])
    return out,np.array(cf),np.array(top),nb
def generate(date=None,alter=False):
    d,names,x=source('TR',date,alter);u,un,y=source('USA',date,alter)
    # gli unici input esterni ai prezzi sono il disegno delle maschere e le famiglie della riserva.
    ids=np.r_[np.arange(71,101),np.arange(171,201),np.arange(271,301),0]
    masks=np.vstack([np.ones(len(names),bool),np.load('et182/disegno/mask_TR.npy')])[ids]
    fam=pd.factorize(metadata('TR').loc[names].family)[0];assert fam.min()>=0
    sec=pd.Index(un).get_indexer('XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split());assert sec.min()>=0
    ib=list(names).index('IE00B5BMR087');jb=list(un).index('SPY')
    offset=d.get_loc('2020-01-02')
    dates=d[offset:];start=np.flatnonzero(~dates.to_period('M').duplicated())
    plans={k+e+r:[[] for _ in masks] for k in labels for e in 'LE' for r in '01'}
    pending=[];hist=[];logs=[];scores=[];hashes=[];betas=[];stages=[]
    for k in start:
        h=offset+k+1
        if h>=len(d) or d[h]>=pd.Timestamp('2026-11-02') or (date and d[h]>pd.Timestamp(date)):break
        while pending and pending[0][0]+21+5<=h:
            o,ok,xx,pred,mom=pending.pop(0)
            assert o+21<=h-5
            z=x[o+21]-x[o];keep=ok&np.isfinite(z)
            target=rank(z[keep]);t=xx[keep];t=t-t.mean(0)
            m=len(t)
            if m<=10:
                scores.append([d[o],d[o+21],d[h],int(ok.sum()),m]+[np.nan]*7)
                continue
            ics=[ic(v[keep],target) for v in pred] if pred is not None else []
            hist.append((o,t.T@t/m,t.T@target/m,ics))
            log=[d[o],d[o+21],d[h],int(ok.sum()),m,ic(mom[keep],target)]
            scores.append(log+ (ics if ics else [np.nan]*6))
        fitted=len(hist)>=12;validations=[g[-1] for g in hist if g[-1]]
        nested=len(validations)>=12
        if fitted:
            G=np.mean([g[1] for g in hist],axis=0);q=np.mean([g[2] for g in hist],axis=0)
            bs=[]
            for s,l in grid:
                n=9+s*2
                bs.append(np.pad(np.linalg.solve(G[:n,:n]+l*np.eye(n),q[:n]),(0,11-n)))
            bs=np.array(bs).T
            betas.append(bs)
        score=np.mean(validations,axis=0) if validations else np.full(6,np.nan)
        best=int(np.argmax(score)) if nested else -1
        logs.append([d[h],d[h-1],len(hist),len(validations),d[hist[-1][0]+21] if hist else None,
                     h-hist[-1][0]-21 if hist else None,best,*score])
        # Il riesame dopo dieci sedute usa gli stessi coefficienti.
        for r in [0,10]:
            j=h+r
            if j>=len(d) or (date and d[j]>pd.Timestamp(date)):break
            v=u.searchsorted(d[j]);assert u[v-1]<d[j] and d[j-1]<d[j]
            ok,xx,mom=features(x[j-127:j]);us,_,um=features(y[v-127:v])
            leaders=np.argsort(-np.where(us&np.isfinite(um),um,-np.inf),kind='stable')[:2]
            extra,aa,bb,perm=united(d,j,x,u,v,y,sec,ib,jb,ok)
            pp=proxies(aa,bb,perm,leaders)
            xx=np.column_stack([xx,extra]);assert np.isfinite(xx).all()
            mom=np.nan_to_num(mom,nan=-1e9)
            allpred=(xx@bs).T if fitted else None
            if r==0:pending.append((j,ok,xx,allpred,mom))
            # R e S fissi. Solo N usa la selezione interna.
            sc=[mom,allpred[1] if fitted else mom,allpred[4] if fitted else mom,allpred[best] if nested else mom]
            sha=hashlib.sha256()
            for item in [ok,xx,*sc,*[val for tup in pp for val in tup]]:
                sha.update(np.ascontiguousarray(item).tobytes())
            hashes.append([d[j],d[j-1],u[v-1],int(ok.sum()),sha.hexdigest()])
            for key,vec in zip(labels,sc):
                order=np.argsort(-np.where(ok,vec,-np.inf),kind='stable')[:ok.sum()]
                for e in 'LE':
                    pair,cf,top,nb=pick(order,pp,masks,fam,e=='E')
                    for t,z in enumerate(pair):
                        for flag in ('1' if r else '01'):
                            path=plans[key+e+flag][t]
                            if r:
                                last=path[-1][1:3]
                                if np.isin(last,top[t]).any() or set(last)==set(z):continue
                            path.append((j-offset,*z,int(cf[t]),nb[t]))
                    if not r:stages.append([d[j],key+e,*names[pair[-1]],*un[leaders],nb[-1]])
    return plans,np.array(hashes,object),logs,scores,stages,betas,ids
if __name__=='__main__':
    a,b,c,g,s,bb,ix=generate()
    pd.DataFrame(b,columns='piano TR USA ammessi sha256'.split()).to_csv(R/'prefissi.csv',index=False)
    col=['S%d_%.2f'%p for p in grid]
    pd.DataFrame(c,columns='piano noto n_fit n_valid fine_esito margine scelta'.split()+col).to_csv(R/'fold.csv',index=False)
    pd.DataFrame(g,columns='origine maturazione primo_uso ammessi validi MOM'.split()+col).to_csv(R/'ic.csv',index=False)
    pd.DataFrame(s,columns='data variante primo secondo USA1 USA2 proxy'.split()).to_csv(R/'coppie_catalogo.csv',index=False)
    np.savez_compressed(R/'piani.npz',rep=ix,beta=bb,**{k:np.vstack([np.column_stack([np.full(len(t),ix[i]),t]) for i,t in enumerate(v)]) for k,v in a.items()})
    print(c[-1],len(c),len(b))
