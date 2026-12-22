"""Prototipo separato, non influenza ET196. Il filtro riceve barre concluse in euro e una famiglia nota alla data."""
from pathlib import Path
import numpy as np,pandas as pd
def affidabili(valori):
 """Segnala le date con copertura inferiore alla metà della mediana delle 20 sedute precedenti."""
 conteggio=pd.Series((np.isfinite(valori)&(valori>0)).sum(1))
 base=conteggio.rolling(20,min_periods=5).median().shift()
 return (~((conteggio<.5*base)|(conteggio==0))).to_numpy()
def scegli(date,dates,valori,codici,famiglie,precedenti=(),ordine=7500,quota=.05,controlla=True):
 """valori ha una riga per seduta e colonne per codice. Zeri per dati assenti. Applica la decisione prima di date."""
 dates=pd.DatetimeIndex(dates)
 assert dates.is_monotonic_increasing and dates.is_unique and 0<quota<=1 and ordine>0
 k=dates.searchsorted(pd.Timestamp(date))
 if k<60:raise ValueError('Servono 60 sedute precedenti')
 history=valori[:k]
 if controlla:
  ok=affidabili(history)
  if not ok[-1]:raise ValueError('Ultima seduta incompleta. Sospendere la nuova selezione')
  history=history[ok]
  if len(history)<60:raise ValueError('Meno di 60 sedute affidabili')
 x=np.asarray(history[-60:],float)
 assert x.shape==(60,len(codici)) and len(codici)==len(famiglie) and len(set(codici))==len(codici)
 x=np.where(np.isfinite(x)&(x>0),x,0.)
 att=(x>0).sum(axis=0);att20=(x[-20:]>0).sum(0);mediana=np.median(x[-20:],0)
 storia=(att>=54)&(att20>=18)&(x[-1]>0)
 volume=storia&(mediana>=ordine/quota)
 selected={};old=set(precedenti);famiglie=np.asarray(famiglie)
 if pd.isna(famiglie).any():raise ValueError('Famiglia mancante')
 for i in np.flatnonzero(volume):
  f=famiglie[i];v=mediana[i]*(1.20 if codici[i] in old else 1.)
  if f not in selected or (-v,codici[i])<selected[f][0]:selected[f]=((-v,codici[i]),i)
 keep=sorted(codici[j] for _,j in selected.values())
 return keep,[int(storia.sum()),int(volume.sum()),len(keep),len(set(keep)-old),len(old-set(keep))]
def compile_data(root):
 import zipfile,hashlib
 path=root.parent/'input'/'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip'
 with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ab1909b7e58d949615e2c586971bc46906b9fdec00b09ed0429e7a228f234ee5'
 fam=pd.read_csv(root/'tmp/families_TR.csv')
 cat=pd.read_csv(root/'inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[fam.ticker]
 dates=pd.DatetimeIndex(np.load(root/'tmp/prices_TR.npz')['dates'])
 dates=dates[(dates>='2023-09-01')&(dates<'2026-11-02')]
 V=np.zeros((len(dates),len(cat)))
 missing=[]
 with zipfile.ZipFile(path) as arc:
  for i,sym in enumerate(cat.symbol):
   name='OLC108/data/prices/'+sym+'.csv.gz'
   if name not in arc.namelist():missing.append(sym);continue
   p=pd.read_csv(arc.open(name),compression='gzip',usecols=['date','volume','observed','close'],parse_dates=['date'],index_col='date').reindex(dates)
   V[:,i]=np.where((p.observed==True)&(p.close>0)&(p.volume>0),p.close*p.volume,0)
 print('file mancanti',missing)
 np.savez_compressed(root/'tmp196/volumi.npz',dates=dates.to_numpy(),valori=V,codici=fam.ticker.to_numpy(str),famiglie=fam.family.to_numpy())
def prova(root):
 z=np.load(root/'tmp196/volumi.npz')
 dates=pd.DatetimeIndex(z['dates']);v=z['valori'];c=z['codici'];f=z['famiglie']
 dates0=dates[~dates.to_period('M').duplicated()];dates0=dates0[dates0>='2024-01-02']
 assert len(dates0)==34
 rows=[];names=[];old=[];old0=[]
 ok=affidabili(v)
 pd.DataFrame({'giorno':dates[~ok],'strumenti':(v[~ok]>0).sum(1)}).to_csv(root/'et196/out/lacune.csv',index=False)
 for stamp in dates0:
  k=dates.searchsorted(stamp)
  keep,stat=scegli(stamp,dates,v,c,f,old)
  assert (keep,stat)==scegli(stamp,dates[:k],v[:k],c,f,old)
  old0,stat0=scegli(stamp,dates,v,c,f,old0,controlla=False)
  rows.append([stamp.date(),dates[k-1].date(),len(c),*stat,stat0[2]])
  names.extend([stamp.date(),x] for x in keep);old=keep
 pd.DataFrame(rows,columns='data fineDati catalogo storici liquidi famiglie ingressi uscite senzaControllo'.split()).to_csv(root/'et196/out/paniere.csv',index=False)
 pd.DataFrame(names,columns=['data','ticker']).to_csv(root/'tmp196/paniere.csv',index=False)
if __name__=='__main__':
 import sys
 root=Path(__file__).resolve().parents[1]
 if '--compila' in sys.argv:compile_data(root)
 prova(root)
