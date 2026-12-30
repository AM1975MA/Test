"""F23 A e C. Relazioni stimate al massimo fino alla vigilia del piano."""
from pathlib import Path
import numpy as np,pandas as pd
def etichette(m):
    tab=pd.read_csv('tmp8/data/W17/privato/universo.csv')
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:names=ar['names']
    t=tab[tab.market==m].set_index('ticker').loc[names]
    assert len(t)==len(names) and not t.gruppo17.isna().any()
    return pd.factorize(t.gruppo17)[0],t
def coeff(y,x):
    a=x-x.mean()
    return np.clip(a@y/(a@a+1.e-6),-2,2)
def prepara_gruppo(g,e,gruppi):
    family,tab=gruppi
    members=np.arange(len(tab)) if g=='FULL' else np.flatnonzero(tab[g].to_numpy(bool))
    bm=int(e['bm']);op=e['op']
    # Le aperture valide e la mediana dei volumi noti prima di h.
    valid=e['ok'] & (op>0) & np.isfinite(op)
    bad=np.vstack((np.zeros((1,len(family)),np.int32),np.cumsum(~valid,axis=0,dtype=np.int32)))
    logr=np.diff(np.log(np.where(valid,op,1.)),axis=0)
    # Un solo rappresentante per gruppo, fissando la priorità per identificativo.
    memo={}
    def calcola(z):
        h,k,a,b=map(int,z[:4]);key=(h,a,b)
        if key in memo:return memo[key]
        if h<66 or not (bad[h,[a,b,bm]]==bad[h-66,[a,b,bm]]).all():return np.zeros(13)
        i=members
        i=i[(bad[h,i]==bad[h-66,i]) & (e['med'][h,i]>0)&(family[i]!=family[a])&(family[i]!=family[b])&(family[i]!=family[bm])]
        ix=i[np.unique(family[i],return_index=True)[1]]
        if len(ix)<6:return np.zeros(13)
        # 65 variazioni giornaliere su 66 aperture, ultima da h−2 a h−1.
        ret=logr[h-66:h-1]
        r=ret[:,ix];idx=ret[:,bm]
        a5=r[-5:].sum(0);prev5=r[-10:-5].sum(0)
        s5=idx[-5:].sum();last=idx[-10:-5].sum()
        # IQR e ampiezza a 5 sedute.
        p,q=np.percentile(a5,[25,75]);p0,q0=np.percentile(prev5,[25,75])
        br=(a5>s5).mean();br0=(prev5>last).mean()
        mat=r[-21:];mat=mat-mat.mean(0)
        norm=np.sqrt((mat**2).sum(0));use=norm>1.e-9
        if use.sum()<6:return np.zeros(13)
        mat=mat[:,use]/norm[use]
        # Correlazione regolarizzata verso l'identità al 10%. Spettro tramite matrice temporale.
        n=mat.shape[1];lam=np.linalg.eigvalsh(mat@mat.T)[-min(n,21):].clip(0)
        prob=(.9*lam+.1)/n
        rest=max(0,n-21)
        entropy=-(prob*np.log(prob)).sum()-rest*.1/n*np.log(.1/n)
        # Vicini scelti sulle prime 60 variazioni, prima degli ultimi cinque giorni.
        first=r[:-5];cen=first-first.mean(0)
        norms=np.sqrt((cen*cen).sum(0))
        def network(j):
            target=ret[:,j];y=target[:-5];y=y-y.mean()
            cor=y@cen/(np.linalg.norm(y)*norms+1.e-15)
            peers=np.argsort(-cor,kind='stable')[:5]
            breadth=(a5[peers]>s5).mean()
            peer=r[:,peers].mean(axis=1)-idx;own=target-idx
            lag=coeff(own[1:60],peer[:59])
            contemporaneo=coeff(own[:60],peer[:60])
            return np.array([breadth,cor[peers].mean(),lag*peer[-1]/.01,
                             (contemporaneo*peer[-5:].sum()-own[-5:].sum())/.04,lag])
        u=network(b)-network(a)
        features=np.array([(q-p)/.04,((q-p)-(q0-p0))/.03,2*br-1,2*(br-br0),prob[-1],np.exp(entropy)/n,
                           u[0],u[1],1.,u[2],u[3],u[4],len(ix)])
        features[:-1]=np.clip(features[:-1],-3,3)
        assert np.isfinite(features).all()
        memo[key]=features
        return features
    return calcola
