import pandas as pd,numpy as np
from pathlib import Path
R=Path('W01'); n=82;B=50000;yr=2496/365.2425
D=pd.read_csv(R/'serie.csv',float_precision='round_trip').query("scenario=='base'")
s=[];v=[]
for length in [72,82]:
 rng=np.random.default_rng(20261231)
 idx=((rng.integers(length,size=(B,(length+5)//6,1))+np.arange(6))%length).reshape(B,-1)[:,:length]
 w=np.array([np.bincount(a,minlength=length) for a in idx],float)
 for (area,t),g in D.groupby(['area','ramo']):
  x=g.iloc[:,4:4+length].values.T
  for k in (5,21):
   for label,arr,j in [('contro zero',x[:,:k],1),('contro UNICA',x[:,1:k]-x[:,[0]],0)]:
    z=w@arr;sd=z.std(0,ddof=1);obs=arr.sum(0);valid=sd>1e-10;assert valid[j];zz=(z[:,valid]-obs[valid])/sd[valid]
    pv=lambda a:(1+(a>=obs[j]/sd[j]).sum())/(B+1)
    s.append([area,t,length,k,label,pv((z[:,j]-obs[j])/sd[j]),pv(zz.max(1))])
  if length==82 and area=='TR':
   for j in [1,2,3,4]:
    a=x[:,j];b=x[:,0];ex=a-b
    for date in range(2020,2027):
     mask=~D.columns[4:].str.startswith(str(date))
     val=lambda r:100*np.expm1(r[mask].sum()/yr)
     v.append([t,g.modello.iloc[j],date,val(a),val(b),val(a)-val(b)])
pd.DataFrame(s,columns='area ramo mesi modelli confronto p p_corretto'.split()).to_csv(R/'famiglie_locali.csv',index=False)
pd.DataFrame(v,columns='ramo modello anno_neutro CAGR UNICA delta'.split()).to_csv(R/'anni_neutri.csv',index=False)
f=pd.read_csv('et207/partenze.csv').query('mesi==36')
f.to_csv(R/'ripartenze_TR.csv',index=False)
pd.read_csv('et207/xlm_completo.csv').query("modello=='U-A'").to_csv(R/'xlm_TR.csv',index=False)
df=pd.read_csv(R/'serie.csv',float_precision='round_trip').query("modello=='U-A'")
cc=[]
for a in df.itertuples(index=False,name=None):
 x=np.array(a[4:]);z=w@x
 lo,hi=np.percentile(np.expm1(z/yr)*100,[2.5,97.5])
 cc.append([*a[:4],lo,hi,(1+(z>=2*x.sum()).sum())/(B+1)])
pd.DataFrame(cc,columns='area ramo modello scenario low high p_zero'.split()).to_csv(R/'stress.csv',index=False)
wl=pd.read_csv(R/'Wolfram.csv')
for i,row in wl.iterrows():
 x=D[(D.area+D.ramo)==row.serie].iloc[:5,4:].values
 np.testing.assert_allclose(row.iloc[1:6].astype(float),100*np.expm1(x.sum(1)/yr),atol=1.e-8,rtol=0)
 np.testing.assert_allclose(row.finale,10000*np.exp(x[1].sum()),atol=1.e-5,rtol=0)
