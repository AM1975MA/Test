"""Sola prima apertura del mese. Tutte le altre stime sono nei due archivi privati."""
from base import *
folder=RES/'previsioni'
folder.mkdir(exist_ok=True)
for m in MK:
    d,nm,_=raw(m)
    ix=np.load(IN24/f'{m}_indici.npy')
    with np.load(IN24/f'{m}_pannello.npz') as data:
        i,j=(data[k][ix] for k in ('i','j'))
        sel=np.flatnonzero(~d.to_period('M').duplicated())[1:]
        take=np.flatnonzero(np.isin(i,sel))
        ii=i[take]
        tab=pd.DataFrame(dict(market=m,ticker=nm[j[take]],data=d[ii],vigilia=d[ii-1],r21=data['r21'][ix[take]],rM=data['rM'][ix[take]]))
    for k in [26,27]:
        with np.load(OUT/f'{m}_{k}_21.npz') as a:
            f=a['fo'][take]
            tab[f'n{k}']=a['nt'][take]
            e=a['end'][take]
            tab[f'ultimo{k}']=d[e].where(e>=0)
            for mod in (['P','L'] if k==26 else ['L','M','X','Cred']):
                for z,met in enumerate('pr'):tab[f'{k}_{mod}_{met}']=f[:,models[k-26].index(mod),z]
    key=tab.data.dt.year.astype(str)
    if m=='TR':key=key+'_'+((tab.data.dt.month-1)//4+1).astype(str)
    for year,sub in tab.groupby(key):
        save(sub,folder/f'{m}_{year}.csv.gz')
