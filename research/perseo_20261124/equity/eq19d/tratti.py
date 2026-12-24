"""Diagnosi successiva al piano, senza modifica delle scelte."""
import pandas as pd,numpy as np
from pathlib import Path
C=Path('eq19d');D=Path('tmp19d')
nav=pd.read_csv(D/'giorni.csv',index_col=0)
a=pd.read_csv(D/'attribuzione.csv.gz').query("scenario=='base'").set_index('giorno')
chips=a.index[(a.usa1=='SMH')&(a.usa2=='SOXX')]
seg=nav.index[:-1];dd=(seg>='2024-07-11')&(seg<'2025-04-07')
rows=[]
for k in ['R149','PRIMO','META','SECONDO','U109']:
 v=nav[k+'_base'].values;r=np.diff(v)/v[:-1];p=v[nav.index.get_loc('2024-07-11')]
 for tag,mask in [('tutto',np.ones(len(r),bool)),('calo',dd)]:
  for name,z in [('chip',seg.isin(chips)),('altre_complete',seg.isin(a.index)&~seg.isin(chips)),('incomplete',~seg.isin(a.index))]:
   s=mask&z
   rows.append([k,tag,name,s.sum(),np.expm1(np.log1p(r[s]).sum()),np.diff(v)[s].sum()/p if tag=='calo' else np.nan])
t=pd.DataFrame(rows,columns='strategia tratto gruppo giorni composto quota_picco_comune'.split())
t.to_csv(C/'tratti.csv',index=False)
print(t.round(5).to_string(index=False))
u=t[t.tratto=='calo'].pivot(index='gruppo',columns='strategia',values='quota_picco_comune')
print(u.R149-u.PRIMO)
print('frazione',u.R149.chip/u.R149.sum())
v=pd.read_csv(C/'coppie.csv')
for cond in [v.rho_pre>=.80,v.rho_pre<.80]:
 b=v[cond];print(len(b),b.rho_durante.median(),b.r1.mean(),b.coppia.mean(),b.r1.std(),b.coppia.std(),sum(b.r1<0),b.entrambi_giu.sum(),b.recupero.sum(),b.danno.sum())
print('top 3 primo');print(v.nlargest(3,'r1')[['mese','r1','coppia']])
print('sensitivity');u=v.drop(v.nlargest(3,'r1').index);print(u[['r1','r2','coppia']].mean(),(1+u[['r1','r2','coppia']]).prod()-1)
rr=np.load(D/'conto_mesi.npz')
ms=pd.period_range('2020-01',periods=82,freq='M').astype(str).to_numpy()
r=[]
for i in [0,3]:
 x=np.log1p(rr['R149'][:,i]);y=np.log1p(rr['PRIMO'][:,i])
 for j in [90,-1]:
  ds=(y-x)[90] if j==90 else np.median((y-x)[:90],axis=0)
  top=np.argsort(-ds)[:3]
  for k,keep in [('fino2025',ms<'2026-01'),('senza1',~np.isin(np.arange(82),top[:1])),('senza3',~np.isin(np.arange(82),top))]:
   def metric(z):return np.expm1(z[:,keep].mean(1)*12)
   z=metric(x)-metric(y)
   r.append([i,j,k,','.join(ms[~keep]),z[90] if j==90 else np.median(z[:90])])
out=pd.DataFrame(r,columns='scenario j metodo esclusi delta'.split())
out.to_csv(C/'sensibilita.csv',index=False)
print(out.to_string(index=False))
