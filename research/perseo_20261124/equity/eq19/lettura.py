"""Diagnostica descrittiva post piano. Quanto cambia la selezione?"""
import pandas as pd,numpy as np
from pathlib import Path
R=Path('eq19');D=Path('tmp19')
t=pd.read_csv(D/'traccia.csv.gz')
f=t[t.area=='TR']
x=f[f.metodo=='R149'].set_index(['paniere','mese']).sort_index()
g=np.load(D/'pairs.npz')
ids=pd.read_csv(R/'conto.csv.gz')[['j','paniere']].drop_duplicates().sort_values('j').paniere.to_numpy()
assert len(ids)==91 and ids[-1]==0
rows=[]
for b,p in enumerate(ids):
 for name in ['H149','R76','HL','U109']:
  a=g['R149'][b];h=g[name][b];s=(a[:,:,None]==h[:,None,:]).any(axis=2).sum(axis=1)
  cnt=(x.loc[p][['diretto1','diretto2']].sum(axis=1)).to_numpy()
  rows.append([p,name,*np.bincount(s,minlength=3),(a==h).all(1).sum(),*np.bincount(cnt,minlength=3)])
pd.DataFrame(rows,columns='paniere contro zero_unita una_unita entrambe stesso_ordine zero_proxy un_proxy due_proxy'.split()).to_csv(R/'concordanza.csv',index=False)
q=pd.read_csv(R/'conto_mesi.csv.gz').query("versione=='EQ17' and j==90 and scenario=='base'").set_index('strategia').iloc[:,4:]
assert q.shape[1]==83
r=q.iloc[:,1:].copy();r.iloc[:,:]=np.diff(np.log(q.values),axis=1)
dis=pd.DataFrame({'mese':x.loc[0].index,'proxy':x.loc[0][['diretto1','diretto2']].sum(axis=1).values,
 'titoli_uguali_U109':(g['R149'][-1,:,:,None]==g['U109'][-1,:,None,:]).any(axis=2).sum(axis=1)})
for k in q.index:dis[k]=r.loc[k].values
dis['vantaggio']=dis.R149-dis.U109;dis.to_csv(R/'attribuzione.csv',index=False)
print(dis.nlargest(4,'vantaggio').to_string(index=False))
print(dis.nsmallest(4,'vantaggio').to_string(index=False))
out=[]
for k in ['R149','H149','U109','R76','HL']:
 for a,b in [(0,48),(48,82),(24,82),(0,82)]:
  log=r.loc[k].to_numpy()[a:b];diff=log-r.loc['U109'].to_numpy()[a:b]
  out.append([k,a,b,np.expm1(log.mean()*12),np.expm1(log.sum()),np.expm1(diff.sum()),np.expm1(np.sort(diff)[:-3].sum())])
pd.DataFrame(out,columns='modello da a annuo12 totale relativo relativo_senza3'.split()).to_csv(R/'periodi.csv',index=False)
