from pathlib import Path
import pandas as pd,numpy as np,json
import zipfile
H=Path('../ht');p=Path('privati');d=pd.read_csv(p/'fine_pari.csv').query("area=='TR'")
rows=[];tc=[];l=np.load(p/'tracce_pari.npz')
with np.load('../ht/sim8/TR_mercato.npz') as z:op=z['op'];div=z['div']
n,N=op.shape
for r in d.itertuples():
 tag='_'.join(['TR',r.modello,r.scenario,r.prova,'libero'])
 o=l[tag+'_eseguiti'];k,j=o[:,:2].astype(int).T
 v=np.unique(j);mat=np.zeros((n,len(v)))
 np.add.at(mat,(k+1,np.searchsorted(v,j)),o[:,2]);lots=mat.cumsum(0)
 cash=10000-np.r_[0,np.bincount(k,weights=o[:,2]*o[:,3]+o[:,4],minlength=n).cumsum()[:-1]]
 rights=(div[:,v]*lots).sum(1).cumsum();y=cash+rights+(op[:,v]*lots).sum(1)
 assert abs(y[-1]-r.finale)<1e-7
 if r.prova=='P' and r.scenario in ('c1','s1'):
  req=dict(returns=(y[1:]/y[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
  (p/f'tc/in{8+len(tc)}.json').write_text(json.dumps(req,separators=(',',':'))+'\n')
  tc.append(tag);np.save(p/f'tc/{tag}.npy',y)
 for j,q in zip(v,lots[-1]):
  if q:rows.append(dict(modello=r.modello,prova=r.prova,scenario=r.scenario,id=j,q=q))
(p/'tc/aggiunte.json').write_text(json.dumps(tc))
text=Path('liquida.py').read_text()
text=text[text.index('cat=pd.read_csv'):text.index('base=a.query')].replace("traces=np.load(p/'tracce_TR.npz')","traces=archivio").replace('tr=traces[tag]',"tr=traces[tag+'_libero']")
holds=pd.DataFrame(rows);full=d
archivio=l
exec(text)
a.to_csv(p/'vendite_pari.csv',index=False)
pd.DataFrame(events).to_csv(p/'dettaglio_pari.csv',index=False)
a[a.apertura.isin([5,9])].to_csv('out/uscita_pari.csv',index=False,float_format='%.10g')
print(a.query("prova=='P' and apertura in [5,9]")[['modello','scenario','apertura','cassa','residuo','totale']].round(2).to_string(index=False))
