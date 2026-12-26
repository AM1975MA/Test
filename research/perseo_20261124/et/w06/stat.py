from pathlib import Path
import pandas as pd,numpy as np
P=Path('W06');M=['TR','USA','EU']
def allof(x):return pd.concat([pd.read_csv(P/f'{m}_{x}.csv') for m in M],ignore_index=True)
r=allof('risultati');counts=allof('controlli').groupby('tipo').n.sum()
assert not r.duplicated(['area','regola','stress','mesi']).any()
print(counts,r.shape)
r.to_csv(P/'risultati.csv',index=False,float_format='%.10g')
a=r.query('mesi==55 and stress==0').copy()
stress=r.query('mesi==55 and stress==3').set_index(['area','regola'])
a=a.join(stress[['CAGR','DD']].add_suffix('_stress'),on=['area','regola'])
a.to_csv(P/'sintesi.csv',index=False,float_format='%.10g')
print(allof('fit').distanza.min(),allof('scelte').distanza.min())
print(allof('scelte').groupby('area').size())
pairs=[('N_storico','N_ridge'),('G_storico','G_ridge'),('C_postT_U','C_preT_U'),('C_postT_U','C_postM_U'),('L_tutto','R_U_0'),('L_lambda','R_U_0'),('L_pesi','R_U_0')]
for j in ['H_U','H_E0013','H_E0414','R_U','R_E0013','R_E0414','A_E0013','A_E0414']:
 for t in ['21','WF']:pairs.append((j+'_'+t,j+'_0'))
for j in ['E0013','E0414']:
 pairs+=[('H_'+j+'_0','H_U_0'),('H_'+j+'_0','H_'+j+'_stop55'),('R_'+j+'_0','R_U_0')]
pairs+=[('H_U_0','HW_U_0'),('G_storico','G_storico_soloPesi'),('G_ridge','G_ridge_soloPesi')]
data=[];rows=[];years=[];diag=[];keys=[]
for m in M:
 z=np.load(P/(m+'_nav.npz'));dates=pd.DatetimeIndex(z['date']);mo=z['mo']
 assert dates[mo[27]]==pd.Timestamp('2022-04-01')
 for k in a[a.area==m].regola:
  y=z[k+'_0']
  for label,start,end in [('2020-23',0,48),('2022-23',27,48),('2024-26',48,82)]+[(str(j),12*(j-2020),min(82,12*(j-2019))) for j in range(2020,2027)]:
   v=y[mo[start]:mo[end]+1];t=(dates[mo[end]]-dates[mo[start]]).days/365.2425
   years.append([m,k,label,100*(v[-1]/v[0]-1),100*((v[-1]/v[0])**(1/t)-1),100*(1-v/np.maximum.accumulate(v)).max()])
  v=np.diff(np.log(y[mo[27:]]))
  assert abs(100*np.expm1(sum(v)*365.2425/1676)-a.query('area==@m and regola==@k').CAGR.item())<1.e-7
  rows.append([m,k,*v])
 for k,h in pairs:
  x=np.array([np.diff(np.log(z[b+'_0'][mo[27:]])) for b in (k,h)])
  data.append(x);keys.append([m,k,h])
  v=x[0]-x[1];best=np.argsort(-v)[:3];adj=v.copy();adj[best]=0
  diag.append([m,k,h,100*np.expm1(v.sum()),100*np.expm1(adj.sum()),*dates[mo[27:-1][best]].strftime('%Y-%m'),(v>1.e-10).sum(),(v< -1.e-10).sum()])
pd.DataFrame(rows,columns=['area','regola',*dates[mo[27:-1]].strftime('%Y-%m')]).to_csv(P/'mesi.csv.gz',index=False)
pd.DataFrame(years,columns='area regola periodo semplice CAGR DD'.split()).to_csv(P/'anni.csv',index=False)
diag=pd.DataFrame(diag,columns='area regola contro relativo senza3 primo secondo terzo positivi negativi'.split())
x=np.stack(data);rate=365.2425/1676
diff=lambda y:100*(np.exp(y[...,0]*rate)-np.exp(y[...,1]*rate))
obs=diff(x.sum(2));rng=np.random.default_rng(600623)
for k in [6,3,12]:
 ix=((rng.integers(0,55,(20000,(54+k)//k,1))+np.arange(k))%55).reshape(20000,-1)[:,:55]
 cnt=np.zeros((len(ix),55));np.add.at(cnt,(np.arange(len(ix))[:,None],ix),1)
 d=diff((cnt@x.reshape(-1,55).T).reshape(len(ix),-1,2))
 se=d.std(axis=0,ddof=1);ok=se>1.e-10
 q=np.quantile((abs(d[:,ok]-obs[ok])/se[ok]).max(axis=1),.95)
 b=diag.copy();b['blocco']=k;b['delta']=obs;b['inf']=obs-q*se;b['sup']=obs+q*se
 b['attivo']=ok
 if k==6:bands=b
 else:bands=pd.concat([bands,b])
 print('blocchi',k,'attivi',ok.sum(),'significativi',((b.inf>0)|(b.sup<0))[ok].sum())
bands.to_csv(P/'bande.csv',index=False,float_format='%.10g')
print(bands.query('blocco==6 and regola in ["N_storico","L_tutto","H_E0013_WF","H_E0414_WF"]').round(2).to_string(index=False))
assert (allof('scelte').fine<allof('scelte').decisione).all()
assert (allof('fit').ultimo_target<allof('fit').esecuzione).all()
