from metodi import *
def process(pair):
    g,m=pair;days,mo,pan=load(pair)
    d,labels=pan['conto'];v,nm,ind=distinct(d,labels);allidx={hashlib.sha256(a.tobytes()).digest():j for j,a in enumerate(v)}
    ixs={k:[allidx[hashlib.sha256(a.tobytes()).digest()] for a in b] for k,(b,names) in pan.items()}
    tab={};meta={}
    for k,(mat,keys) in pan.items():
        tab['ix_'+k]=ixs[k];tab['label_'+k]=keys
    # Statistiche economiche per ciascun tratto consecutivo di tutti gli schemi diagnostici.
    for n,r in [(8,4),(8,2),(10,5)]:
        split=np.array_split(np.arange(82),n)
        for fold in itertools.combinations(range(n),r):
            test=np.zeros(82,bool);test[np.concatenate([split[i] for i in fold])]=1
            train=~test if r!=2 else np.convolve(test.astype(int),np.ones(5,dtype=int),mode='same')==0
            for mask in [train,test]:
                sub=np.flatnonzero(mask)
                for part in np.split(sub,np.flatnonzero(np.diff(sub)>1)+1):
                    a,b=mo[part[0]],mo[part[-1]+1]
                    if (a,b) not in meta:meta[a,b]=stats(v[:,a:b+1])
    file=f'{g}_{m}.npz'
    with np.load(Q/('conti_'+file)) as a,np.load(Q/('storia_'+file)) as b:
        h=b['nomi'].tolist()
        targets=[j for j,x in enumerate(h) if x.startswith(('W40/','W40B/','W40C/'))]
        indices=targets+list(range(569+393+48,len(d)))
        keys=[h[j].split('/')[1] if j<len(h) else labels[j][4:] for j in indices]
        keys=[('B_'+k if j<len(h) and h[j].startswith('W40B/') else 'C_'+k if j<len(h) and h[j].startswith('W40C/') else k) for j,k in zip(indices,keys)]
        assert len(set(keys))==len(keys)
        np.savez_compressed(Q/('dati_'+file),days=days.values,mo=mo,nomi=nm,ret=mon(v,mo),fam=list(pan),
          estremi=list(meta),tratti=list(meta.values()),nomi_operativi=keys,operativi=d[indices],
          slot_sel=a['sel'],date_locali=a['date'],local=a['local'],keep=a['keep'],identita=h,**tab)
    print(g,m,len(meta),flush=True)
if __name__=='__main__':parallel(process,U)
