import pandas as pd,numpy as np
from itertools import combinations
from scipy.stats import norm,rankdata,skew,kurtosis
from pathlib import Path
R=Path('W01');B=50000;n=82;yr=2496/365.2425
D=pd.read_csv(R/'serie.csv',float_precision='round_trip').query("scenario=='base'")
areas=['TR','USA','EU'];X={};names={}
for m in areas:
 for t in 'CA':
  df=D.query('area==@m and ramo==@t')
  names[m,t]=df.modello.to_list()
  X[m,t]=df.iloc[:,4:].values.T
def pv(x,a):return (1+(x>=a).sum())/(len(x)+1)
def ci(x):return np.percentile(x,[2.5,97.5])
def cg(x):return np.expm1(x/yr)*100
def roll(a):
 return np.maximum.accumulate(a,axis=0)
stats=[];comp=[];sens=[];over=[];months=[];year=[];metrics=[];breaks=[]
for (m,t),x in X.items():
 z=x[:,1];d=z-x[:,0]
 for key,w in [('assoluto',z),('vantaggio',d)]:
  for k in [1,3,5,10]:
   idx=np.argsort(-w)[:k];months.append([m,t,key,k,' '.join(D.columns[4:][idx]),w[idx].sum()/w.sum()*100,cg(w.sum()-w[idx].sum()),np.expm1(w.sum()-w[idx].sum())*100])
 for i in range(0,n,12):
  r=np.expm1(x[i:i+12,:5].sum(0))*100
  year.append([m,t,2020+i//12,*r])
 for j in range(5):
  ret=np.expm1(x[:,j]); metrics.append([m,t,names[m,t][j],sum(ret>0),ret.std(ddof=1)*np.sqrt(12)*100,ret.mean()/ret.std(ddof=1)*np.sqrt(12),ret.mean()/np.sqrt(np.mean(np.minimum(ret,0)**2))*np.sqrt(12),ret.min()*100,ret.max()*100])
 # CSCV: distinct full paths, 80 months and two offsets.
 keep=np.sort(np.unique(x.round(10),axis=1,return_index=True)[1]);u=np.expm1(x[:,keep]);sr=u.mean(0)/u.std(0,ddof=1)
 for offset in [0,2]:
  oos=[];chosen=[];uu=u[offset:offset+80]
  for sel in combinations(range(10),5):
   a=np.repeat(np.isin(np.arange(10),sel),8)
   score=lambda v:v.mean(0)/v.std(0,ddof=1)
   si=score(uu[a]);so=score(uu[~a]);winner=np.argmax(si)
   chosen.append(winner);oos.append(rankdata(so)[winner]/(len(so)+1))
  over.append([m,t,len(keep),offset,len(oos),np.mean(np.array(oos)<=.5),chosen.count(1)])
 s=sr[1];u1=u[:,1];den=np.sqrt(1-skew(u1,bias=False)*s+(kurtosis(u1,fisher=False,bias=False)-1)*s*s/4)
 for trials in [1,5,len(keep),100,1000]:
  e=np.euler_gamma;target=0 if trials==1 else sr.std(ddof=1)*((1-e)*norm.ppf(1-1/trials)+e*norm.ppf(1-1/(trials*np.e)))
  sens.append([m,t,trials,s*np.sqrt(12),target*np.sqrt(12),norm.cdf((s-target)*np.sqrt(n-1)/den)])
for block in [3,6,12]:
 rng=np.random.default_rng(20261225+block)
 idx=((rng.integers(n,size=(B,(n+block-1)//block,1))+np.arange(block))%n).reshape(B,-1)[:,:n]
 w=np.array([np.bincount(a,minlength=n) for a in idx],float)
 vals={}; maxima=[];paired=[];absmax=[]
 for key,x in X.items():
  g=w@x;obs=x.sum(0)
  a=g[:,1];ab=obs[1];d=g[:,1:]-g[:,[0]];adv=obs[1:]-obs[0]
  sd=d.std(0,ddof=1);z=(d-adv)/sd
  dif=cg(g[:,1:])-cg(g[:,[0]]);p=cg(obs[1:])-cg(obs[0]);sig=dif.std(0,ddof=1)
  maxima.append(z.max(1));paired.append(np.abs((dif-p)/sig).max(1));absmax.append(((g-obs)/g.std(0,ddof=1)).max(1))
  vals[key]=(a,ab,d,adv,sd,z,dif,p,sig,g,obs)
 maxZ=np.max(maxima,axis=0);crit=np.quantile(np.max(paired,axis=0),.95);maxa=np.max(absmax,axis=0)
 for (m,t),(a,ab,d,adv,sd,z,dif,p,sig,g,obs) in vals.items():
  k=0
  rc=pv((d-adv).max(1),max(0,adv.max()))
  T=adv/sd;rec=np.where(T < -np.sqrt(2*np.log(np.log(n))),T,0)
  spa=pv((z+rec).max(1),max(0,T.max()))
  stats.append([m,t,block,cg(ab),*ci(cg(a)),pv(a-ab,ab),pv(maxa,ab/a.std(ddof=1)),p[k],*ci(dif[:,k]),pv(d[:,k]-adv[k],adv[k]),pv(maxZ,T[k]),p[k]-crit*sig[k],p[k]+crit*sig[k],rc,spa])
  if block==6:
   for j in range(len(p)):
    comp.append([m,t,names[m,t][j+1],p[j],*ci(dif[:,j]),pv(d[:,j]-adv[j],adv[j]),pv(maxZ,T[j]),p[j]-crit*sig[j],p[j]+crit*sig[j]])
 if block==6:
  b=pd.read_csv('et207/log_mesi.csv').query("modello=='U-A' and scenario=='base' and tranche==0").set_index('ramo').iloc[:,3:]
  for u,v in [('C','CM'),('CM','AM'),('AM','A'),('C','A')]:
   a,h=b.loc[u].values,b.loc[v].values;d=w@(a-h);ob=(a-h).sum()
   breaks.append([u,v,cg(a.sum()),cg(h.sum()),cg(a.sum())-cg(h.sum()),*ci(cg(w@a)-cg(w@h)),pv(d-ob,ob)])
for nm,rows,cols in [('test',stats,'area ramo blocco CAGR low high p_zero p_zero_max delta lowD highD p_diff p_max simL simH RC SPA'),('famiglia',comp,'area ramo modello delta lowD highD p_diff p_max simL simH'),('calendario',breaks,'ramo1 ramo2 CAGR1 CAGR2 delta low high p'),('concentrazione',months,'area ramo misura k mesi quota_log CAGR_residuo cumulato_residuo'),('annuali',year,'area ramo anno UNICA U-A U-M X UO'),('rischio',metrics,'area ramo modello positivi vol Sharpe Sortino minimo massimo'),('CSCV',over,'area ramo percorsi offset combinazioni PBO vittorie_IS_UA'),('DSR',sens,'area ramo tentativi Sharpe soglia DSR')]:
 a=pd.DataFrame(rows,columns=cols.split());a.to_csv(R/(nm+'.csv'),index=False)
 if nm=='test':print(a.query('blocco==6 or area=="TR"').round(4).to_string(index=False))
 if nm in ['calendario','CSCV']:print(a.round(4).to_string(index=False))
