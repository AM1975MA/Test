import pandas as pd,numpy as np
from pathlib import Path
R=Path('W02');a=pd.read_csv(R/'mesi.csv').query("scenario=='base'");d=pd.read_csv(R/'ua_mesi.csv').query("scenario=='base'")
B=50000;years=1676/365.2425
def weight(n,b):
 rng=np.random.default_rng(20261225+b)
 idx=((rng.integers(n,size=(B,(n+b-1)//b,1))+np.arange(b))%n).reshape(B,-1)[:,:n]
 return np.array([np.bincount(j,minlength=n) for j in idx],float)
rows=[];extra=[];qq=[]
def test(group,x,labels,block,yrs):
 n=x.shape[0];w=weight(n,block);s=w@x;v=x.sum(0)
 cg=lambda r:100*np.expm1(r/yrs)
 obs=cg(v[::2])-cg(v[1::2]);boot=cg(s[:,::2])-cg(s[:,1::2]);sig=boot.std(0,ddof=1)
 maxq=np.quantile(np.max(abs((boot-obs)/sig),axis=1),.95)
 diff=s[:,::2]-s[:,1::2];d=v[::2]-v[1::2];err=diff.std(0,ddof=1)
 Z=np.max((diff-d)/err,axis=1)
 for j,(m,k,ref) in enumerate(labels):
  xx=x[:,j*2];yy=x[:,j*2+1]
  top=(xx-yy).argsort()[-3:];rest=(xx-yy).sum()-(xx-yy)[top].sum()
  rows.append([group,block,m,k,ref,obs[j],obs[j]-maxq*sig[j],obs[j]+maxq*sig[j],(1+np.sum(Z>=d[j]/err[j]))/(1+B),cg(rest),sum(xx>yy)])
  if block==6:
   qq.append([group,m,k,ref,cg(xx.sum()),cg(yy.sum()),*np.percentile(cg(s[:,j*2]),[2.5,97.5]),*np.percentile(boot[:,j],[2.5,97.5])])
def col(m,k):return a[(a.area==m)&(a.variante==k)].log.values
def ua(k,model):return d[(d.variante==k)&(d.modello==model)].log.values
for block in (3,6,12):
 for g,pairs in [('primario',[('N','M'),('NR','N')]),('controllo',[('N','R')]),('storico',[('Cpre','Apre'),('Cpost','Apost')])]:
  labels=[(m,k,ref) for m in ['TR','USA','EU'] for k,ref in pairs]
  x=np.array([col(m,j) for m,k,ref in labels for j in [k,ref]]).T
  test(g,x,labels,block,years if g!='storico' else 2496/365.2425)
 x=np.array([ua(k,l) for k in ['N','NR','R'] for l in ['U-A','UNICA']]).T
 test('stop',x,[(k,'U-A','UNICA') for k in ['N','NR','R']],block,years)
 x=np.array([ua(k,'U-A') for k in ['Cpost','CMpost','Cpost','Cpre']]).T
 test('storicoUA',x,[('TR','Cpost','CMpost'),('TR','Cpost','Cpre')],block,2496/365.2425)
for (k,l),g in d.groupby(['variante','modello']):
 if k not in ['N','NR','R','Cpost','CMpost','M']:continue
 x=g.log.values;idx=x.argsort()[-3:];yrs=years if len(x)==55 else 2496/365.2425
 extra.append([k,l,' '.join(g.mese.iloc[idx].str[:7]),100*np.expm1((x.sum()-x[idx].sum())/yrs),100*np.expm1(x[:-10].sum()/(yrs-304/365.2425)),100*np.expm1(x[-10:].sum())])
for nm,rr,cols in [('bande',rows,'famiglia blocco area_o_ranking modello confronto differenza min95 max95 p_corretto relativo_annuo_senza3 mesi_vinti'),('percentili',qq,'famiglia area_o_ranking modello confronto cagr cagr_rif min95 max95 diff_min diff_max'),('omissioni',extra,'ranking modello mesi cagr_senza3 cagr_pre26 ytd26')]:
 t=pd.DataFrame(rr,columns=cols.split());t.to_csv(R/(nm+'.csv'),index=False)
 if nm=='bande':print(t[t.blocco==6].round(3).to_string(index=False))
