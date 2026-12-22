"""Verifica economica OLC. Griglia delle sole 226 serie effettivamente richieste."""
from types import SimpleNamespace
import numpy as np
import pandas as pd

def olc(days,observed,start):
    raw=np.load('tmp196/olc.npz')
    ix=raw['ids']
    assert np.array_equal(days.values,raw['dates']) and len(np.unique(ix))==len(ix)
    assert raw['cols'].tolist()=='open low high close volume dividend split_ratio observed'.split()
    op,lo,hi,cl,vol,div,split,flag=raw['raw'].T.transpose(0,2,1)
    assert ((split[start:]==1)|np.isnan(split[start:])).all()
    good=(flag==1)&(lo>0)&(cl>0)&(vol>0)&(op>0)&(hi>=lo)&(op>=lo-1e-6)&(op<=hi+1e-6)
    d=np.arange(len(days))[:,None]
    prev=np.maximum.accumulate(np.where(good,d,-1),axis=0)
    prior=np.roll(prev,1,axis=0);prior[0,:]=-1
    execute=good & observed[:,ix] & (prior>=0)
    last=np.maximum.accumulate(np.where(execute,d,-1),axis=0)
    price=np.where(last<0,1.,np.take_along_axis(op,last,axis=0))
    ref=np.where(prior<0,price,np.take_along_axis(cl,prior,axis=0))
    volume=np.where(good,vol,0.)
    rolling=np.lib.stride_tricks.sliding_window_view(volume,20,axis=0)
    median=np.median(rolling,axis=-1)
    cap=np.zeros_like(volume)
    cap[20:]=np.floor(median[:-1]*.05)
    index=np.full(observed.shape[1],-1,int);index[ix]=np.arange(len(ix))
    return SimpleNamespace(ix=ix,index=index,price=price,pc=ref,lo=lo,execute=execute,cap=cap,vol=volume,div=np.nan_to_num(div))

def check_volume(case,rows):
    df=pd.DataFrame(rows,columns='gruppo modello slot oltre10 oltre100 massimo acquistiTagliati dividendi cagrSoloPrezzo'.split())
    out=pd.read_csv('et196/out/volume.csv').query('caso==@case').set_index(['gruppo','modello']).sort_index()
    agg=df.groupby(['gruppo','modello']).agg(dict(slot='sum',oltre10='sum',oltre100='sum',massimo='max',acquistiTagliati='sum',dividendi='median',cagrSoloPrezzo='median'))
    assert out.index.equals(agg.index)
    np.testing.assert_allclose(agg.to_numpy(),out[agg.columns].to_numpy(),rtol=6e-11,atol=2e-11)

def cashflows(raw,case,credit,k,a,q,first,days,units,ids,reference):
    l=raw.index[a]
    assert (l>=0).all() and raw.execute[k,l].all()
    if case=='capienza':
        assert np.all(q<=raw.cap[k,l])
    assert np.all(credit[:first+1]==0.)
    loc=raw.index[ids]
    payment=np.einsum('ij,ij->i',units[:-1],raw.div[first+1:,loc])
    np.testing.assert_allclose(payment,np.diff(credit[first:]),atol=2.e-10,rtol=0.)
    # Controllo terminale aggiuntivo. Ogni singola variazione di quote partecipa solo agli stacchi successivi.
    assert abs(np.sum(q*raw.remaining[k,l])-credit[-1])<1.e-7
    pairs,inv=np.unique(k*len(raw.ix)+l,return_inverse=True)
    bypair=np.bincount(inv,weights=abs(q))
    row,col=np.divmod(pairs,len(raw.ix))
    ratio=bypair/raw.vol[row,col]
    g=(reference[-1]/reference[0])**(365.2425/(days[-1]-days[first]).days)-1
    return [len(pairs),np.count_nonzero(ratio>.10+1.e-10),np.count_nonzero(ratio>1.+1.e-10),ratio.max(),credit[-1],g]
