"""F14. Il filtro mensile e la graduatoria precedono il calcolo degli esiti descrittivi."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G
assert __debug__
def schermo(o,v,ok,median):
    assert len(o)==64
    use=ok&(o>0)&(v>0)&np.isfinite(v)&np.isfinite(o)
    tv=np.where(use[-21:],o[-21:]*v[-21:],0.).mean(0)
    am=(use[-63:].sum(0)>=50)&use[-1]&(o[-1]<=9500)&(median>=100)&(tv>=1e6)
    # La classifica richiede anche estremi veri e almeno 49 variazioni giornaliere.
    with np.errstate(divide='ignore',invalid='ignore'):
        r=np.log(o[1:]/o[:-1])
        valid=use[1:]&use[:-1];n=valid.sum(0)
        r=np.where(valid,r,0.)
        den=np.sqrt(np.maximum(0,(np.square(r).sum(0)-r.sum(0)**2/n)/(n-1)))
        score=(np.log(o[-1]/o[0])-.5*np.log(o[-1]/o[-6]))/(np.maximum(.002,den)*np.sqrt(63))
    return am,np.where(am&use[0]&use[-6]&(n>=49)&np.isfinite(score),score,-np.inf)
def run(m,X,L,B,U):
    tab=pd.read_csv(X/'W17/privato/universo.csv');tab=tab[tab.market==m]
    with np.load(X/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        np.testing.assert_array_equal(raw['names'],tab.ticker)
    with np.load(L/f'{m}_mercato.npz') as z:e=dict(z)
    o,v,ok,med,div,mo,days=(e[j] for j in ('op','vol','ok','med','div','mo','days'))
    groups=np.r_[np.ones((1,len(tab)),bool),tab[G[1:]].to_numpy(bool).T]
    assert (groups[1::2]^groups[2::2]).all()
    elig=np.zeros((82,len(tab)),bool);scores=np.full(elig.shape,-np.inf)
    for t,b in enumerate(mo[:-1]):
        if b<64:continue
        elig[t],scores[t]=schermo(o[b-64:b],v[b-64:b],ok[b-64:b],med[b])
    picks=np.full((len(G),82,2),-1)
    for t,score in enumerate(scores):
        rank=np.argsort(-score,kind='stable');rank=rank[np.isfinite(score[rank])]
        for j,fl in enumerate(groups):
            top=rank[fl[rank]][:2]
            picks[j,t,:len(top)]=top
    np.savez_compressed(U/f'{m}_filtro.npz',ammessi=elig,score=scores,picks=picks)
    # Tutto ciò che segue resta fuori dal simulatore.
    rows=[];assert np.array_equal(days,e['days'])
    with np.load(B/f'{m}_piani.npz') as a:
        first=np.stack([np.where(a[g+'_Z_w'][:,0]>0,a[g+'_Z_ids'][:,0],-1)[mo[:-1]] for g in G])
    for t,b in enumerate(mo[:-1]):
        if b<64:continue
        i=b+1;f=mo[t+1]
        mature=ok[i]&ok[f]&(o[i]>0)&(o[f]>0)
        with np.errstate(invalid='ignore',divide='ignore'):
            r=np.where(mature,100*((o[f]+div[i+1:f+1].sum(0))/o[i]-1),np.nan)
        for j,g in enumerate(G):
            k=groups[j]&elig[t];u=r[k&mature];p=picks[j,t,0];q=first[j,t]
            if len(u):lo,mid,hi,mx=np.percentile(u,[10,50,90,100])
            else:lo=mid=hi=mx=np.nan
            r1=r[q] if 0<=q<len(k) else np.nan
            rows.append(dict(area=m,gruppo=g,t=t,mese=str(days[b])[:7],platea=k.sum(),validi=len(u),p10=lo,p50=mid,p90=hi,massimo=mx,
                  media=u.mean() if len(u) else np.nan,positivi=(u>0).mean() if len(u) else np.nan,
                  top=r[p] if p>=0 else np.nan,primo=r1,incluso=int(k[q]) if 0<=q<len(k) else np.nan))
    pd.DataFrame(rows).to_csv(U/f'{m}_opportunita.csv',index=False,float_format='%.12g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    X,L,B,U=map(Path,sys.argv[1:5]);U.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[5:] or ['TR','USA','EU']:run(m,X,L,B,U)
