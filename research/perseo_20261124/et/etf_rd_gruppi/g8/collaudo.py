"""Riscontro indipendente dalle curve private e controllo del volume delle varianti."""
import pandas as pd,numpy as np
from pathlib import Path
V=Path('g8');R=Path('g8priv')
def pct(x):return 100*(np.prod(x)-1)
with np.load('sim8/TR_mercato.npz') as tr,np.load('sim3/TR_nav.npz') as h:
    base=h['lungo_FULL_c1_H'][tr['mo']];strong=base[1:]/base[:-1]>=1.1-1.e-12
ord22=(np.arange(82)>=24)&(np.arange(82)<47)&~strong
assert strong.sum()==13 and ord22.sum()==22
cases=[('conti','conto'),('robusto','robusto'),('orizzonti','orizzonti')]
rows=[];volumes=[];checks=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo=e['mo']
        if m=='TR':vol=e['vol'];med=e['med']
    for gen,name in cases:
        df=pd.read_csv(V/(gen+'.csv')).query('area==@m')
        vals=[];n=0
        with np.load(R/f'{m}_{name}.npz') as path:
            for a in df.itertuples():
                key=a.scenario+a.modello
                if key not in path:continue
                y=path[key];o=path[key+'o'];n+=1
                assert len(y)==mo[-1]+1 and y[0]==10000 and y.min()>0 and len(o)==a.ordini
                q=y[mo];f=q[1:]/q[:-1];dd=y/np.maximum.accumulate(y)-1
                age=np.zeros(len(y),int)
                for i in range(1,len(y)):
                    if dd[i]<-1.e-12:age[i]=age[i-1]+1
                stall=(age[mo[24]+1:mo[60]+1]>=63).sum()
                assert stall==a.stallo,(key,m,stall,a.stallo)
                vals.extend(abs(np.array([y[-1],100*dd.min(),pct(f),pct(f[:48]),pct(f[24:60]),pct(f[ord22]),pct(f[strong]),pct(f[~strong]),o['fee'].sum()])-
                        [a.finale,a.calo,a.intero,a.prima24,a.triennio,a.ord22,a.forti,a.altri69,a.spese]))
                if m=='TR' and a.scenario=='c1':
                    k=o['day'].astype(int);j=o['id'].astype(int)
                    u,idx=np.unique(k*vol.shape[1]+j,return_inverse=True)
                    v=np.bincount(idx,weights=abs(o['qty']));p=np.minimum(vol,med).ravel()[u]
                    crit=v>.01*p;eur=abs(o['qty'])*o['price']
                    volumes.append(dict(modello=a.modello,eseguiti=len(o),etf_sedute=len(v),oltre1=crit.sum(),quota_pct=100*eur[crit[idx]].sum()/eur.sum(),costi_pb=1.e4*(o['fee']/y[k]).sum()))
        assert max(vals)<1e-6 and n==(48 if gen=='conti' else 12)
        rows.append(dict(area=m,tabella=gen,percorsi=n,scarto_max=max(vals)))
    for g in ['FULL']+[f'{i:02}{s}' for i in range(1,16) for s in 'AB']:
        with np.load(R/f'{m}_{g}_eventi.npz') as a,np.load(R/f'{m}_{g}_scenari.npz') as b,np.load(R/f'{m}_{g}_stime.npz') as s:
            h=a['h'];assert (np.diff(h)>0).all() and (h>=63).all()
            assert np.array_equal(a['y'],b['c1'],equal_nan=True)
            assert np.array_equal(s['ML'],b['pc1'],equal_nan=True)
            assert (np.sum(h[:,None]+11<h[None,:],axis=0)[np.isfinite(b['R'])]>=16).all()
out=pd.DataFrame(volumes);d=pd.read_csv(V/'quantita.csv').query("scenario=='c1' and periodo=='intero'").set_index('modello')
np.testing.assert_allclose(out.set_index('modello').loc[d.index,'quota_pct'],d.oltre1_pct_valore)
out.to_csv(V/'volumi_c1.csv',index=False,float_format='%.10g')
pd.DataFrame(rows).to_csv(V/'collaudo.csv',index=False,float_format='%.8g')
print(len(rows),sum(r['percorsi'] for r in rows),max(r['scarto_max'] for r in rows))
