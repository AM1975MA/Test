"""G8F-G. Eventi in più ipotesi e previsioni realmente disponibili a ogni data."""
from valuta import *
CAL=SC[:4]
def cases(e,g,fac):
    m=e['m'];a=load(R/f'{m}_{g}_eventi.npz');x=a['x'][:,:13];h=a['h']
    full=g=='FULL';fast,_,_=cover(e,g,fac);blank=np.full_like(a['swap'],-1)
    results={'c1':a['y']}
    for sc in (SC if full else CAL):
        if sc=='c1':continue
        y,o,c=fast(sc,blank);target=[]
        for t,b in zip(h,a['end']):
            if t+11>=len(y):target.append(np.nan);continue
            one=blank.copy();one[t:b]=a['swap'][t:b]
            yy,_,_=fast(sc,one)
            np.testing.assert_array_equal(y[:t+S[sc][0]+1],yy[:t+S[sc][0]+1])
            target.append(1e4*np.log(yy[t+11]/y[t+11]))
        results[sc]=np.array(target)
    pred={s:fit(x,results[s],h)[0] for s in CAL}
    np.testing.assert_array_equal(pred['c1'],load(R/f'{m}_{g}_stime.npz')['ML'])
    if full:
        for months in [36,48,72]:
            k=e['mo'][months];ix=h<k
            for sc in CAL:
                u=fit(x[ix],np.where(h[ix]+11<k,results[sc][ix],np.nan),h[ix])[0]
                np.testing.assert_array_equal(u,pred[sc][ix])
    v=np.stack(list(pred.values()));st=dict(R=v.min(0),U=v.mean(0))
    np.savez_compressed(R/f'{m}_{g}_scenari.npz',**results,**st,**{'p'+k:u for k,u in pred.items()})
if __name__=='__main__':
    configure();fac=factories();start=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            cases(e,g,fac)
            if g in ['FULL','05B','10B','15B']:print(m,g,round(time.time()-start,1),flush=True)
