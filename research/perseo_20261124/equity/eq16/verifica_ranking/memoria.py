from pathlib import Path
import pandas as pd,numpy as np
R=Path('eq16v')
d=pd.read_csv('eq16/decisioni.csv');rows=[]
def calc(a,pred):
 u=a[a.market=='TR'];b=a.net-a.pred;bl=u.net-u.pred
 return pred+(b.mean()+bl.mean())/2,((1+(a.net>0).sum())/(2+len(a))+(1+(u.net>0).sum())/(2+len(u)))/2
for x in d.itertuples():
 a=pd.read_csv('tmp16/proposte_'+x.ramo+'.csv')
 t=x.data[:7]+'-01'
 a=a[(a.replica==0)&(a.end<t)&a.net.notna()]
 u=a[a.market=='TR']
 assert a.end.max()==x.ultimo_esito and a.end.max()<t<=x.data and x.noto<x.data
 assert [len(a),sum(a.net>0),len(u),sum(u.net>0)]==[x.n,x.successi,x.n_TR,x.successi_TR]
 gain,freq=calc(a,x.pred)
 np.testing.assert_allclose([gain,freq],[x.vantaggio,x.frequenza],atol=1e-12,rtol=0)
 passed=x.attivo and gain>0 and freq>.5
 assert passed==x.passa
 num=0;without=None
 for i in a.index:
  g,v=calc(a.drop(i),x.pred)
  if (x.attivo and g>0 and v>.5)!=passed:num+=1
  if a.loc[i,'date']=='2025-09-03' and a.loc[i,'market']=='TR':without=v
 rows.append([x.ramo,x.data,x.ultimo_esito,len(a),sum(a.net>0),len(u),sum(u.net>0),x.attivo,gain,freq,passed,num,without])
y=pd.DataFrame(rows,columns='ramo data ultimo_esito n esiti_positivi n_TR positivi_TR attivo margine frequenza cambia omissioni_decisive frequenza_senza_settembre'.split())
print(y.to_string(index=False));y.to_csv(R/'memoria.csv',index=False)
d=pd.read_csv('eq17/episodi_rettificata.csv').query("partenza==0 and regola in ['TIENI','CASSA','COMPRA']")
assert np.allclose(d.finale/d.iniziale-1,d.rendimento)
z=d.pivot(index='dal',columns='regola',values='rendimento')
for k in 'BQG':
 f=pd.read_csv(f'eq17/configurazioni_{k}.csv').query("market=='TR'").set_index('date')
 z['configurazioni_'+k]=f.loc[z.index,'conf']
z['acquisto_meno_cassa']=z.COMPRA-z.CASSA
print(z.to_string());z.to_csv(R/'episodi.csv')
