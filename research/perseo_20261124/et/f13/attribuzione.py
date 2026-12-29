"""Esclusioni a consuntivo. I percorsi di ordini restano gli originali."""
import pandas as pd,numpy as np,sys
from pathlib import Path
from criteri import G
B,O=map(Path,sys.argv[1:3])
d=pd.read_csv(O/'sintesi_mesi.csv');out=[];cash=[];mix=[]
for m,x in d.groupby('area'):
    y=x[x.t<47]
    for year in range(2020,2024):
        for seg,cond in [('solo',y.mese.str.startswith(str(year))),('senza',~y.mese.str.startswith(str(year)))]:
            v=y[(y.forte==0)&cond]
            out.append(dict(area=m,anno=year,tipo=seg,mesi=len(v),**(((v[['H','I','F','P','T','C','W','PM','J','K','Y','Z']]/100+1).prod()-1)*100).to_dict()))
    with np.load(B/f'{m}_piani.npz') as z,np.load(B/f'{m}_nav.npz') as nv:
        q=z['FULL_T_q'][:-1];w=z['FULL_T_w'][:-1]
        a=pd.read_csv(O/f'decisioni_{m}.csv')
        mo=np.flatnonzero(~pd.DatetimeIndex(nv['days']).to_period('M').duplicated())
        active=np.repeat(a.V.values,np.diff(mo)).astype(bool)
        avail=q[:,0]*(1-w.sum(1))
        cash.append(dict(area=m,segnali=a.V.sum(),giorni=active.sum(),liberi=(active&(q.sum(1)==1)).sum(),
                         sufficiente=(active&(avail>=.125-1e-10)).sum(),max_libero=avail[active].max() if active.any() else 0))
for sc in ['c1','c2','s1','s2']:
    df=pd.read_csv(O.parent/'rientri'/f'criteri_{sc}.csv')
    for (m,k),v in df[df.gruppo!='FULL'].groupby(['area','regola']):
        mix.append(dict(area=m,scenario=sc,regola=k,casi=len(v),vantaggio=v.ord_F.sum(),ord_e_forti=(v.ord_F*v.forti_F).sum(),
            anche_iniziali=(v.ord_F*v.forti_F*v.forti47_F).sum(),anche_saldo=(v.ord_F*v.forti_F*v.forti47_F*v.nov_F).sum(),tutti=v.tutti.sum()))
for data,k in [(out,'anni_ordinari'),(cash,'cassa'),(mix,'tenuta')]:pd.DataFrame(data).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
