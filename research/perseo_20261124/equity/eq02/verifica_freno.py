"""Verifica separata di soglie, causalità e peso di dominio, senza importare il calcolo."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import softmax

def eventi(q,az):
    d=pd.DatetimeIndex(q['dates'])
    cl=pd.DataFrame(q['close'][-len(d):])
    sig=np.log(cl).diff().rolling(63,min_periods=50).std().shift().to_numpy()
    op,lo,pc,seen,ls=(q[k][:,:-2] for k in ('O','L','PC','observed','low_observed'))
    idx=seen&((op<=pc*.945)|(ls&(lo<=pc*.945)))&(sig>0)
    if az:idx[:,-1]=False
    k,j=np.where(idx[:-5]&seen[5:])
    y=(op[k+5,j]/np.minimum(op[k,j],.945*pc[k,j])-1)/sig[k,j]
    labels=np.where(y<=-1,0,np.where(y>=1,2,1))
    return k,labels

def aggrega(data,cut):
    k,labels=data
    ok=k+5<cut
    dates,cnt=np.unique(k[ok],return_counts=True)
    wt=1.0/np.repeat(cnt,cnt)
    mass=np.bincount(labels[ok],weights=wt)/len(dates)
    return int(ok.sum()),len(dates),int(dates.max()+5),mass

def run():
    base=Path('eq02/out')
    q=np.load('tmpstock/q.npz')
    q2=np.load('tmp/prices_USA.npz')
    d=pd.DatetimeIndex(q['dates'])
    e=eventi(q,True);f=eventi(q2,False)
    logs=pd.read_csv(base/'freno.csv')
    params=pd.read_csv(base/'freno_parametri.csv',float_precision='round_trip')
    dist={t:np.load(f'tmp02/dist_{t}.npy',mmap_mode='r') for t in 'BC'}
    ln=np.log(q['close'])
    assert len(logs)==118 and len(params)==59*19
    assert len(logs.drop_duplicates(['mese','modello']))==118
    n=0
    for a in logs.itertuples():
        i=d.searchsorted(pd.Timestamp(a.mese+'-01'))
        s,h,k,v=aggrega(e,i)
        assert s==a.eventi_azioni and h==a.date_azioni
        if a.modello=='C':
            u,r,m,z=aggrega(f,i)
            assert u==a.eventi_etf and r==a.date_etf
            k=max(k,m);v=.5*(v+z)
        else:
            assert a.eventi_etf==a.date_etf==0
        assert d[k]==pd.Timestamp(a.ultimo_esito)<d[i]
        np.testing.assert_allclose(v,[a.ribasso,a.stasi,a.rialzo],atol=1.e-10)
        tab=params[(params.mese==a.mese)&(params.modello==a.modello)]
        mu,sd=tab[['centro','scala']].to_numpy()[1:].T
        beta=tab[['down','flat','up']].to_numpy()
        # Ricostruzione dalla finestra tagliata alla vigilia di ogni prima apertura.
        log=ln[i-64:i]
        def trend(h):
            z=np.arange(h)-(h-1)/2.
            return z@log[-h:]/(z@z)
        def vol(h):return np.nanstd(np.diff(log[-h-1:],axis=0),axis=0,ddof=1)
        sig=vol(63)
        b=trend(5)
        draw=log[-1]-np.nanmax(log[-63:],axis=0)
        m5=log[-1,-1]-log[-6,-1]
        alert=(draw[-1]<=np.log(.92) or m5<=np.log(.95))
        x=[np.log(sig),np.full(len(sig),alert),b/sig,(b-trend(21))/sig,draw/sig,vol(10)/sig,
           np.full(len(sig),m5),np.full(len(sig),draw[-1])]
        if a.modello=='C':x.append(np.zeros(len(sig)))
        x=np.clip(np.nan_to_num((np.column_stack(x)-mu)/sd),-4,4)
        pr=softmax(beta[0]+x@beta[1:],axis=1)
        stop=np.where((not alert)&(pr[:,0]-pr[:,2]<.1),np.clip(3*sig,.055,.12),.055)
        np.testing.assert_allclose(stop,dist[a.modello][i,:-2],atol=1e-10,rtol=0)
        n+=len(sig)-1
    print('Freno verificato',len(logs),'stime mensili,',n,'soglie azionarie alle prime aperture')

if __name__=='__main__':run()
