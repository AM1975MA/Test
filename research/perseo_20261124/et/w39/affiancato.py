"""Controllo esplorativo dopo il primo risultato. Stesso calendario di disponibilità per ciascuno stato."""
from motore39 import *
def single(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    split=fore[4,:2];pooled=fore[4,2];assert np.all(~np.isfinite(split)|np.isfinite(pooled[None]))
    paths=[];rows=[];fills=[];signals=[];inv=[]
    for control in range(2):
        test=fore.copy()
        if control:test[4,:2]=np.where(np.isfinite(split),pooled[None],np.nan)
        book=options(test)
        tags=[('STATO','STATO'),('COMUNE','COMUNE'),('SOGLIA20','SOGLIA20')] if not control else [('PARI','STATO'),('PARI20','SOGLIA20')]
        for tag,source in tags:
            pl=rules(ps,ix,end,alt,book,fixed[source],mo)
            v,f,lim,er,act,held,path=simulate(m,pl,ix,end,z['keep'])
            rows.append(w.record(m,g,tag,'cap_rit',f,v,lim,w.exposure(m,v,f),days))
            paths.append(v);signals.append(act);inv.append(held);fills.append(f)
    np.savez_compressed(Q/f'pari_{g}_{m}.npz',v=paths,nomi=[r['metodo'] for r in rows],azioni=signals,stati=inv,ordini=np.concatenate(fills),lim=np.r_[0,np.cumsum(list(map(len,fills)))])
    print(m,g,flush=True)
    return rows
if __name__=='__main__':
    data=batch(single);priv('affiancato',sum(data,[]))
