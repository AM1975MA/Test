"""Verifica delle bande F04 sui NAV giornalieri. Nessun utilizzo delle serie mensili del programma principale."""
import numpy as np,pandas as pd,sys
from pathlib import Path
assert __debug__
src=Path(sys.argv[1])/'esiti'
dst=Path(sys.argv[2])
dst.mkdir(exist_ok=True,parents=True)
steps,keys=[],[]
for market in ('TR','EU','USA'):
    with np.load(src/f'{market}_nav.npz') as series:
        dates=series['days'].astype('datetime64[M]')
        month=np.r_[0,np.flatnonzero(dates[1:]!=dates[:-1])+1]
        assert len(month)==83 and np.all(np.diff(dates[month]).astype('int64')==1)
        for scenario in ('cap_rit','vol1'):
            for mode in ('prenotata','mediana'):
                prefix=f'FULL_{scenario}_{mode}_'
                for comparator in ('BP','ETF','R','M126','H_modoBP'):
                    ratio=series[prefix+'H'][month]/series[prefix+comparator][month]
                    steps.append(np.diff(np.log(ratio)))
                    keys.append((market,scenario,mode,comparator))
reference=pd.read_csv(src/'bande.csv').set_index(['area','scenario','cassa','contro','periodo','blocco'])
assert len(reference)==540 and reference.index.is_unique
allret=np.array(steps)
rows=[]
for period,ret in [('intero',allret),('fino2025',allret[:,:72]),('dal2024',allret[:,48:])]:
    n=ret.shape[1];m=ret.mean(axis=1)*1200
    for length in (3,6,12):
        rng=np.random.default_rng(29032026)
        sets=[]
        for _ in range(100):
            starts=rng.integers(0,n,size=(100,(n+length-1)//length))
            draw=np.concatenate([(starts[:,i,None]+np.arange(length))%n for i in range(starts.shape[1])],axis=1)[:,:n]
            sets.append(ret[:,draw].mean(axis=-1)*1200)
        sample=np.concatenate(sets,axis=1)
        sd=sample.std(axis=1,ddof=1)
        maxima=np.amax(abs((sample-m[:,None])/sd[:,None]),axis=0)
        c=np.sort(maxima)[9500]
        errors=[]
        for j,key in enumerate(keys):
            row=reference.loc[(*key,period,length)]
            values=[m[j],sd[j],c,m[j]-sd[j]*c,m[j]+sd[j]*c,(1+(maxima>=abs(m[j]/sd[j])).sum())/10001]
            errors.append(max(abs(row[['log_annuo','se','critico','basso','alto','p_maxT']].values-values)))
        assert max(errors)<1.e-6
        j=keys.index(('TR','cap_rit','prenotata','BP'))
        rows.append(dict(periodo=period,blocco=length,contrasti=len(keys),errore_max=max(errors),
          stima_TR=m[j],basso_TR=m[j]-sd[j]*c,alto_TR=m[j]+sd[j]*c))
out=pd.DataFrame(rows)
out.to_csv(dst/f'bande_{sys.argv[3]}.csv',index=False,float_format='%.12g')
print(out)
