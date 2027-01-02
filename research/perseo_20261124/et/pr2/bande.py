"""Intervalli descrittivi simultanei, 36 contrasti fissati, stessi blocchi per ogni serie."""
from base import *
def result():
    y=[];col=[]
    for a in AREAS:
        m=load(PR/(a+'_test.npz'));mo=m['mo']
        for sc in ['c1','c2']:
            for k in ['R','L']:
                x=monthly(m[sc+k],mo)-monthly(m[sc+'Z'],mo)
                y.append(10000*x)
                col.append((a,sc,k))
    y=np.array(y).T
    masks=np.column_stack([M47,M13,np.ones(82,bool)]).astype(float)
    rng=np.random.default_rng(20270102)
    idx=((rng.integers(0,82,(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    w=np.stack([np.bincount(i,minlength=82) for i in idx])
    freqs=w@masks
    keep=(freqs>0).all(1);w=w[keep];freqs=freqs[keep]
    obs=masks.T@y/masks.sum(0)[:,None]
    boots=np.stack([(w*m)@y for m in masks.T],axis=1)/freqs[:,:,None]
    sd=boots.std(0,ddof=1);assert (sd>0).all()
    limit=np.quantile(np.max(np.abs((boots-obs)/sd),axis=(1,2)),.95)
    out=[]
    for j,key in enumerate([47,13,82]):
        for i,(a,sc,k) in enumerate(col):
            out.append(dict(area=a,sc=sc,mod=k,mesi=key,repliche=len(boots),soglia=limit,media_pb=obs[j,i],
                minimo_pb=obs[j,i]-limit*sd[j,i],massimo_pb=obs[j,i]+limit*sd[j,i]))
    save(out,'bande')
if __name__=='__main__':result()
