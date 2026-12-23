from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
R=Path('eq16');T=Path('tmp16');rng=np.random.default_rng(16261223)
d=pd.read_csv(T/'mesi.csv');y=pd.read_csv(T/'annuali.csv');a=y[y.finestra=='anno'];b=y[y.mesi==10]
def mat(g,k):return g.pivot(index='id',columns='anno' if 'anno' in g else 'mese',values=k).loc[d.id.unique()].values
def corr(x,y):
 x=x-x.mean(-1,keepdims=True);y=y-y.mean(-1,keepdims=True)
 return (x*y).sum(-1)/np.sqrt((x*x).sum(-1)*(y*y).sum(-1))
def boot(n):
 return ((rng.integers(n,size=(5000,(n+5)//6,1))+np.arange(6))%n).reshape(5000,-1)[:,:n]
def stat(v):return [v[-1],*np.quantile(v[:-1],[.25,.5,.75]),(v[:-1]>0).sum()]
cols=['catalogo','p25','mediana90','p75','positivi90']
out=[];det=[];ma=boot(82)
for label,g in [('annuale',a),('senza26',a[a.anno!=2026]),('gen_ott',b),('senza22',a[a.anno!=2022]),('mensile',d),('prima',d[d.mese<'2024']),('dopo',d[d.mese>='2024'])]:
 for k in ['HX','CX','KX','AX','HUNICA','HUO','coppia']:
  X=mat(g,k)
  for l in ['EW','fisso','Q','mediana','positivi','p90','top10','sigma','rango','hit10','coppia']+(['media'] if 'anno' in g else []):
   Y=mat(g,l);r=corr(X,Y);rho=corr(rankdata(X,axis=1),rankdata(Y,axis=1))
   ci=np.quantile(corr(X[-1,ma],Y[-1,ma]),[.025,.975]) if label=='mensile' else [np.nan]*2
   out.append([label,k,l,X.shape[1],*stat(r),rho[-1],np.median(rho[:-1]),*ci])
   if label in ['annuale','mensile']:
    det.extend(zip([label]*91,[k]*91,[l]*91,g.id.unique(),r,rho))
f=pd.DataFrame(out,columns=['periodo','conto','confronto','n']+cols+['spearman','spearman90','lo95','hi95'])
f.to_csv(R/'correlazioni.csv',index=False)
pd.DataFrame(det,columns='periodo conto confronto id pearson spearman'.split()).to_csv(T/'correlazioni.csv',index=False)
print(f.query("conto=='HX' and ((confronto=='EW') or (periodo=='annuale' and confronto in ['media','mediana','top10','coppia','rango','hit10']))").round(3).to_string(index=False))
# Confronti tra panieri dello stesso anno.
cross=[]
for v,g in a.query('id!=0').groupby('anno'):
 for k in ['EW','media','mediana','p90','top10','coppia','hit10']:
  cross.append([v,k,g.HX.corr(g[k]),g.HX.corr(g[k],method='spearman'),g[k].std(),g.HX.std()])
pd.DataFrame(cross,columns='anno contro r rho sd_contro sd_X'.split()).to_csv(R/'entro_anno.csv',index=False)
print(pd.DataFrame(cross).pivot(index=0,columns=1,values=2).round(2))
xx={k:np.log1p(mat(d,k)) for k in ['HX','HUNICA','CX','AX','KX','EW','fisso','Q','iniziali','coppia']}
xx.update(selezione=xx['coppia']-xx['EW'],valle=xx['HX']-xx['coppia'],oltre=xx['HX']-xx['EW'])
assert np.allclose(xx['HX'],xx['EW']+xx['selezione']+xx['valle'])
p=[];j1,j2=boot(48),boot(34)
for k,z in xx.items():
 a0=z[:,:48];b0=z[:,48:];delta=12*(b0.mean(1)-a0.mean(1))
 vb=12*(b0[-1,j2].mean(1)-a0[-1,j1].mean(1))
 p.append([k,*[v for x in [a0,b0] for v in stat(np.expm1(12*x.mean(1)))[:4]],*stat(delta),*np.quantile(vb,[.025,.975])])
p=pd.DataFrame(p,columns=['metrica']+[t+k for t in ['pre_','post_'] for k in cols[:4]]+cols+['lo95','hi95'])
p.to_csv(R/'ponte.csv',index=False);print(p[['metrica','pre_catalogo','post_catalogo','catalogo','mediana90','positivi90','lo95','hi95']].round(4).to_string(index=False))
q=[]
for lo,hi in [(0,48),(48,82),(48,60),(60,82),(0,12),(12,24),(24,36),(36,48),(60,72),(72,82)]:
 for k in ['hit10','rango','top10','p90','sigma','positivi','mediana','n']:
  q.append([lo,hi,k,*stat(mat(d,k)[:,lo:hi].mean(1))])
pd.DataFrame(q,columns=['lo','hi','metrica']+cols).to_csv(R/'opportunita.csv',index=False)
res=[]
for exc in [[],[2020],[2022],[2020,2022],[2026],[2020,2022,2026],[2025,2026]]:
 keep=~np.isin(np.arange(82)//12+2020,exc);pre=keep&(np.arange(82)<48);post=keep&~pre
 for k in ['HX','EW','coppia','oltre']:
  z=xx[k];v=z[:,pre].mean(1)*12;w=z[:,post].mean(1)*12
  res.append(['+'.join(map(str,exc)) or 'tutti',k,pre.sum(),post.sum(),np.expm1(v[-1]),np.expm1(w[-1]),*stat(w-v)])
pd.DataFrame(res,columns=['esclusi','misura','n_pre','n_post','prima','dopo']+cols).to_csv(R/'sensibilita.csv',index=False)
for y0,g in d[d.id==0].groupby(d.mese.str[:4]):
 v=a[(a.id==0)&(a.anno==int(y0))].iloc[0];assert abs(np.prod(1+g.HX)-1-v.HX)<1e-10
for v in [a,b]:assert v.shape[0]==637
