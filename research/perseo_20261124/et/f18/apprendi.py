"""F18. Pronostici mensili a due memorie nel solo sottouniverso liquido. I risultati si aprono con embargo."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.stats import rankdata
from indicatori import normal,feature,rank
from criteri import G
assert __debug__
def fit(tab,mo,indice,keep,n):
    h=mo[:n]+1
    last=np.full(n,-1,int);ntrain=np.zeros(n,int);nval=ntrain.copy();scelta=ntrain.copy();fiducia=ntrain.copy();calo=ntrain.copy()
    ic=np.full((n,2),np.nan);qualita=ic.copy();voti=ic.copy();top=np.full((n,2),-1,int);beta=np.full((n,2,9),np.nan)
    val=[];idx=[];grams=[];rhs=[];inputs=[];scores=[];ids=[];y=[];j=0;utile=[]
    for t,b in enumerate(h):
        am,raw,esito=tab[t]
        nomi=np.flatnonzero(am&keep)
        x=normal(raw[nomi]) if len(nomi) else np.empty((0,9))
        assert np.isfinite(x).all()
        inputs.append(x);ids.append(nomi);y.append(esito[nomi])
        while j<t and mo[j+1]+5<=b:
            r=y[j];ok=np.isfinite(r)
            if ok.sum()>=10:
                z=inputs[j][ok];z=z-z.mean(0)
                grams.append(z.T@z/len(z));rhs.append(z.T@rank(r[ok])/len(z))
                idx.append(j)
                if np.isfinite([*ic[j],*qualita[j]]).all():val.append(j)
            j+=1
        ntrain[t]=len(idx)
        if idx:last[t]=mo[idx[-1]+1]
        assert last[t]<0 or last[t]+5<=b
        if b>=64:calo[t]=indice[b-1]<indice[b-64]
        sl=np.array(val[-12:],int);nval[t]=len(sl)
        if len(sl):
            assert mo[sl[-1]+1]+5<=b
            stat=(ic[sl]+qualita[sl])/2.
            voti[t]=stat.mean(0)-stat.std(0)
            if len(sl)>=6:
                scelta[t]=int(voti[t,1]>voti[t,0]+1e-12)
                r=scelta[t]
                fiducia[t]=int(ic[sl,r].mean()>1e-12 and qualita[sl,r].mean()>1e-12)
        s=np.full((len(nomi),2),np.nan)
        if len(idx)>=12 and len(nomi)>=10:
            w=np.exp2((np.array(idx)-t)[None,:]*np.array([[0.],[1./6]]))
            w/=w.sum(1,keepdims=True)
            a=(w@np.asarray(grams).reshape(len(idx),-1)).reshape(2,9,9)
            beta[t]=np.linalg.solve(a+.1*np.eye(9),(w@np.array(rhs))[...,None])[...,0]
            s=x@beta[t].T
            ix=np.argsort(-s,axis=0,kind='stable')[:2]
            top[t]=nomi[ix[0]]
            r=y[t];ok=np.isfinite(r)
            if ok.sum()>=10:
                vr=(rankdata(r,nan_policy='omit')-1)*2/(ok.sum()-1)-1
                qualita[t]=vr[ix].mean(0)
                xx=rankdata(s[ok],axis=0);xx-=xx.mean(0)
                den=np.linalg.norm(xx,axis=0)*np.linalg.norm(vr[ok])
                ic[t]=np.divide(vr[ok]@xx,den,out=np.full(2,np.nan),where=den>0)
        scores.append(s)
    return dict(t=np.arange(n),h=h,ntrain=ntrain,last=last,nval=nval,scelta=scelta,fiducia=fiducia,calo=calo,ic=ic,qualita=qualita,voti=voti,top=top,
      ends=np.cumsum([0]+list(map(len,ids))),ids=np.concatenate(ids),scores=np.vstack(scores),y=np.concatenate(y),beta=beta)
def run(m):
    base=Path('tmp8/data')
    with np.load(f'sim8/{m}_mercato.npz') as z:mo,days,o,ok,div,bm=[z[k] for k in ('mo','days','op','ok','div','bm')]
    with np.load(base/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert k[0]>127 and (np.diff(k)==1).all()
        c=np.log(raw['close'][k[0]-127:k[-1]+1]);names=raw['names']
    with np.load(f'sim14/{m}_filtro.npz') as r:elig=r['ammessi']
    df=pd.read_csv(base/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
    np.testing.assert_array_equal(df.ticker.values,names)
    groups=np.r_[np.ones((1,len(df)),bool),df[G[1:]].to_numpy(bool).T]
    assert (groups[1::2]^groups[2::2]).all()
    bm=int(bm);tab=[];bench=[]
    for t,b in enumerate(mo[:-1]):
        h=b+1;a=h+1;end=mo[t+1]
        dense,raw=feature(c[h:h+127])
        am=dense&elig[t];am[bm]=False
        valid=ok[a]&ok[end]&(o[a]>0)&(o[end]>0)
        y=np.where(valid,(o[end]+div[a+1:end+1].sum(0))/o[a]-1,np.nan)
        bench.append(y[bm]);tab.append((am,raw,y))
    checks=[]
    for g,keep in zip(G,groups):
        ar=fit(tab,mo,o[:,bm],keep,82)
        np.savez_compressed(f'sim18/{m}_{g}_fit.npz',**ar,benchmark=bench)
        for u in (36,48,72):
            if g!='FULL':break
            # Rimuovere l'ultimo esito e tutti i successivi. La previsione emessa non deve cambiare.
            st=tab[:u];a,x,y=st[-1];st[-1]=(a,x,np.full_like(y,np.nan))
            cut=fit(st,mo[:u+1],o[:mo[u-1]+1,bm],keep,u)
            for tag,v in cut.items():
                if tag in ('ic','qualita','y'):continue
                np.testing.assert_array_equal(v,ar[tag][:len(v)])
            checks.append(dict(area=m,taglio=u,errori=0))
    pd.DataFrame(checks).to_csv(f'f18/risultati/prefissi_{m}.csv',index=False)
    print(m,'ok',flush=True)
if __name__=='__main__':
    for m in sys.argv[1:] or ['TR','USA','EU']:run(m)
