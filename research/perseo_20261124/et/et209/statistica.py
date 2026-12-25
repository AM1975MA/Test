from pathlib import Path
import numpy as np,pandas as pd
P=Path('et209')
def read(k):return pd.read_csv(P/(k+'.csv.gz'))
t=read('conti');m=read('mesi');q=read('qualita');p=read('piani');r=read('rischio')
assert len(t)==91*34*5 and t.errore.max()<.00001
assert not t.duplicated(['paniere','modello','gestione','scenario']).any()
years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-04-01')).days/365.2425
def cagr(l):return np.expm1(l/years)*100
assert np.max(abs(t.cagr-cagr(m.iloc[:,4:].sum(axis=1))))<1e-8
for g in ['P','V']:
 assert r[r.gestione==g].groupby(['paniere','data']).sigma_target.std().max()<1e-10
print('max error',t.errore.max())
t=t.set_index(['gestione','scenario','modello','paniere']).sort_index()
m=m.set_index(['gestione','scenario','modello','paniere']).sort_index()
models=['R','L','H','M','N','T','C','D','J','NC','F','JL']
primary=['N','T','C','D','J']
rows=[];details=[];diff=[];sub=[];ext=[];events=[]
for g in ['P','V','U']:
 for k in models:
  if k=='F' and g!='P':continue
  for ref in (['R']+({'NC':['N'],'J':['JL'],'F':[]}.get(k,[]))):
   a=t.loc[g,'base',k];b=t.loc[g,'base',ref]
   dv=a.cagr-b.cagr;dd=a.dd-b.dd
   u=m.loc[g,'base',k]-m.loc[g,'base',ref]
   no3=pd.Series(100*np.expm1(np.sort(u.values)[:,:-3].sum(1)),index=a.index)
   no1=pd.Series(100*np.expm1(np.sort(u.values)[:,:-1].sum(1)),index=a.index)
   js=(t.loc[g,'insieme',k].cagr-t.loc[g,'insieme',ref].cagr)
   details.append(pd.DataFrame(dict(gestione=g,modello=k,rif=ref,delta=dv,dd_delta=dd,senza1=no1,senza3=no3,insieme=js)))
   for z,ind in [('90',a.index[1:]),('cat',[0])]+[(str(tag),a.index[1+i*30:31+i*30]) for i,tag in enumerate([40,60,80])]:
    def med(x):return np.median(x.loc[ind])
    rec={c:med(a[c]) for c in a}
    rec.update(gestione=g,modello=k,rif=ref,universo=z,delta=med(dv),dd_delta=med(dd),p10=dv.loc[ind].quantile(.10),p90=dv.loc[ind].quantile(.90),
     vittorie=(dv.loc[ind]>1e-8).sum(),pari=(abs(dv.loc[ind])<=1e-8).sum(),con_dd=((dv.loc[ind]>1e-8)&(dd.loc[ind]<=1+1e-8)).sum(),
     senza1=med(no1),senza3=med(no3),positivi3=(no3.loc[ind]>1e-8).sum(),vincono_stress=(js.loc[ind]>1e-8).sum())
    for sc in ['costi','ritardo','insieme','stress']:
     ca=t.loc[g,sc,k].cagr;cb=t.loc[g,sc,ref].cagr
     rec[sc+'_cagr']=med(ca);rec[sc+'_delta']=med(ca-cb)
    rows.append(rec)
   if g=='P' and k in primary:
    for month in u.columns:
     events.append([k,month,u.loc[0,month],u.iloc[1:][month].median(),u.iloc[1:][month].mean(),(u.iloc[1:][month]>1e-10).sum()])
out=pd.DataFrame(rows)
out.to_csv(P/'sintesi.csv',index=False)
pd.concat(details).to_csv(P/'differenze.csv')
pd.DataFrame(events,columns='modello mese cat mediana media positivi'.split()).to_csv(P/'episodi.csv',index=False)
for un in ['90','cat']:
 for k in models:
  u=q[(q.paniere==0) if un=='cat' else (q.paniere>0)]
  f=u[u.modello==k];z=f[['ic','top10','top2_neutro','pct1','pct2','rend1','rend2']].mean()
  ext.append(dict(universo=un,modello=k,**z,esiti=f.noti.sum(),posti=len(f)*2))
 for k,ref in [('C','R'),('D','R'),('NC','N'),('J','JL')]:
  v=p[(p.paniere==0) if un=='cat' else (p.paniere>0)]
  def ix(z,m):return z[z.modello==m].set_index(['piano','paniere'])
  a,b=ix(v,k),ix(v,ref)
  assert (a.a==b.a).all()
  change=a.b!=b.b
  r1=ix(u,k).rend2;r0=ix(u,ref).rend2
  y=(r1-r0)[change.reindex(r1.index)].dropna()
  sub.append([un,k,ref,len(a),change.sum(),len(y),(y>0).sum(),(y==0).sum(),100*y.mean(),100*y.median(),100*y.groupby(level=0).mean().mean(),y.index.get_level_values(0).nunique(),a.loc[change,'rango_b'].median()])
pd.DataFrame(sub,columns='universo modello rif posti cambi noti migliora pari media mediana media_date date rango'.split()).to_csv(P/'sostituzioni.csv',index=False)
pd.DataFrame(ext).to_csv(P/'predizione.csv',index=False)
print(out.query("universo=='90' and rif=='R'")[['gestione','modello','cagr','dd','vol','delta','con_dd','vittorie','insieme_delta','senza3']].round(2).to_string(index=False),flush=True)
rng=np.random.default_rng(20261225);bands=[]
arr=np.stack([m.loc['P','base',k].values for k in ['R']+primary])
def calc(w):
 y=cagr((w@arr.reshape(-1,55).T).reshape(len(w),6,91))
 z=y[:,1:]-y[:,:1]
 return np.concatenate([np.median(z[:,:,1:],axis=-1),z[:,:,0]],1)
point=calc(np.ones((1,55)))[0]
for block in [6,3,12]:
 n=20000
 ind=((rng.integers(55,size=(n,(55+block-1)//block,1))+np.arange(block))%55).reshape(n,-1)[:,:55]
 w=np.zeros((n,55));np.add.at(w,(np.arange(n)[:,None],ind),1)
 reps=np.vstack([calc(a) for a in np.array_split(w,20)])
 err=reps.std(0,ddof=1)
 crit=np.quantile((abs(reps-point)/err).max(1),.95)
 for j,k in enumerate(primary*2):
  bands.append([block,k,'90' if j<5 else 'cat',point[j],point[j]-crit*err[j],point[j]+crit*err[j],*np.quantile(reps[:,j],[.025,.975]),crit,n])
pd.DataFrame(bands,columns='blocco modello universo delta inf sup marginale025 marginale975 critico repliche'.split()).to_csv(P/'bande.csv',index=False)
