"""Audit retrospettivo volumi. Nessun volume contemporaneo usato per scegliere."""
from pathlib import Path
import numpy as np,pandas as pd
B=Path('W18');P=B/'privato'
cat=pd.read_csv(P/'anagrafica.csv');fam=pd.read_csv(P/'famiglie_TR.csv')
old=pd.read_csv('W17/privato/universo.csv');orig=old[old.market=='TR'].reset_index(drop=True)
grid=np.load('rebuild/senza/grid_TRd2.npz')
d=pd.DatetimeIndex(grid['dates'])
v=np.load('conto_TR/barre.npz',mmap_mode='r')['raw'][:,:,4]
new=np.load(P/'TR_mercato.npz');names=new['names'];D=pd.DatetimeIndex(new['dates']);z=new['daily']
newmap=fam.set_index('ticker').loc[names]
vol=np.column_stack([v,z[D.get_indexer(d),:,3]])
ar=[];ris=[];summ=[]
for tag in pd.read_csv(B/'conti.csv').query("area=='TR' and scenario=='base'").strategia:
 o=np.load(P/f'TR_{tag}_conto.npz')['base_ord'];ix=o['day'];ids=o['id'];q=abs(o['qty']);x=vol[ix,ids]
 k=(q>x)&(x>0);ua=ids>=len(orig)
 for t,j,b,g in zip(ix[k],ids[k],q[k],x[k]):
  name=orig.symbol.iloc[j] if j<len(orig) else names[j-len(orig)]
  ar.append([tag,d[t],name,b,g,b/g])
 ris.append([tag,len(o),len(np.unique(ids[ua])),int(k.sum()),int((k&ua).sum()),int((x<=0).sum()),int((~np.isfinite(x)).sum())])
 if tag in ['Stretta','Selettiva','Nuovi','Locale']:
  a=pd.read_csv(P/'contributi.csv').query("area=='TR' and strategia==@tag")
  h=a[a.nuovo]
  u=h.titolo.map(newmap.giavisto)
  summ.append([tag,h.pnl.sum(),h.loc[~u,'pnl'].sum(),a.loc[~a.nuovo,'pnl'].sum(),h.loc[h.titolo=='CSKR.MI','pnl'].sum(),a.pnl.sum()])
pd.DataFrame(ar,columns='strategia data ticker quantita volume frazione'.split()).to_csv(P/'casi_volume.csv',index=False)
for f,rows,cols in [('volumi',ris,'strategia movimenti nuovi oltre_volume oltre_volume_nuovi volume_zero volume_mancante'),('attribuzione',summ,'strategia pnl_nuovi pnl_indice_diverso_etichetta pnl_originali pnl_corea_nuovo pnl_totale')]:
 h=pd.DataFrame(rows,columns=cols.split());print(h.round(2).to_string(index=False));h.to_csv(B/(f+'.csv'),index=False)
