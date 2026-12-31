"""F26. Costruzione del piano e validazione temporale della scelta netta."""
import numpy as np
from collections import defaultdict
def coppie(base,w,ids,righe,stop):
    # L'ultimo giorno della coppia serve esclusivamente a disattivarla.
    refs={(int(t['h']),int(t['proposto'])):t for t in righe if t['proposto']!=t['scelto']}
    out=defaultdict(list);old={}
    for h in range(stop):
        live={}
        for i in np.flatnonzero((base[h]!=ids[h])&(w[h]>0)):
            b,j=int(base[h,i]),int(ids[h,i]);pair=b,j
            if pair not in old:
                t=refs.get((h,b),{})
                assert t.get('scelto',j)==j
                ev=dict(t,h=h,b=b,B=j,slot=[],C=int(t.get('C',b)),D=int(t.get('D',b)))
                out[h].append(ev)
            else:ev=old[pair]
            ev['slot'].append((h,i))
            live[pair]=ev
        old=live
    return dict(out)
def costruisci(base,w,events,policy,stallo,scelte=None,only=None,stop=None):
    ids=base.copy();changed=0;coll=0;tried=0;dec=0
    for h,rows in events.items():
        if only is not None and h!=only:continue
        if stop is not None and h>=stop:continue
        if stallo is not None and not (h and stallo[h-1]>=63):continue
        tried+=len(rows)
        op=scelte.get(h,'O') if policy=='E' else policy
        if op=='O':continue
        for r in rows:
            if r[op]==r['b']:continue
            dec+=1
            for day,i in r['slot']:
                if stop is not None and day>=stop:break
                assert base[day,i]==r['b'] and w[day,i]>0
                ids[day,i]=r[op]
    bad=(ids[:,0]==ids[:,1])&(w>0).all(1)&(ids!=base).any(1)
    ids[bad]=base[bad]
    diff=(ids!=base)&(w>0)
    return ids,dict(idonee=tried,ammesse=dec,conflitti=int(bad.sum()),sedute_diverse=int(diff.any(1).sum()),nomi_diversi=int(diff.sum()))
def dati(rows,age):
    h=rows[0]['h']
    mean=lambda k:np.mean([r.get(k,0.) for r in rows])
    return np.clip([1.,len(rows)-1,mean('peso'),mean('acc'),float(age[h-1]>=63),
       mean('accordo'),mean('jaccard'),mean('minimo'),mean('ampiezza'),mean('distanza'),
       np.mean([r['D']!=r['b'] for r in rows]),np.mean([r['D']==r['B'] for r in rows]),
       np.mean([r.get('dopo_pb',0.)-r.get('prima_pb',0.) for r in rows])/100.,mean('margine')/100.],-3,3)
def stima(h,x,y,mo):
    # Una riga per rinnovo, due azioni × due ritardi di base.
    n=len(h);p=x.shape[1];months=len(mo)-1
    trial=np.full((n,3,4),np.nan);pred=np.full((n,4),np.nan)
    B=np.zeros((months,p,4));rec=np.zeros((months,4),int)
    assert np.isfinite(x).all() and (np.diff(h)>0).all()
    for t,first in enumerate(mo[:-1]):
        train=np.flatnonzero(h+2+21+5<=first)
        assert np.isfinite(y[train]).all()
        inner=train[np.isfinite(trial[train,0,0])][-48:]
        rec[t]=len(train),len(inner),h[train[-1]]+23 if len(train) else -1,0
        if len(train)<12:continue
        if len(inner)>=8:
            loss=((trial[inner]-y[inner,None,:])**2).mean((0,2))
            rec[t,3]=int(loss.argmin())
        X=x[train];Y=y[train];co=np.zeros((3,p,4));co[0,0]=Y.mean(0)
        for j,pen in enumerate([1.,10.],1):
            co[j]=np.linalg.solve(X.T@X+np.diag([0.]+[pen]*(p-1)),X.T@Y)
        B[t]=co[rec[t,3]]
        ix=(h>=first)&(h<mo[t+1])
        trial[ix]=(x[ix]@co).transpose(1,0,2);pred[ix]=x[ix]@B[t]
    return pred,rec,B
def decidi(rows,pred):
    if not np.isfinite(pred).all():return 'O'
    a=pred.reshape(2,2).min(0)
    if not any(r['D']!=r['b'] for r in rows):a[1]=-np.inf
    if max(a)<=.001:return 'O'
    return 'D' if a[1]>=a[0] else 'B'
