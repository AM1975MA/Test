from pathlib import Path
import numpy as np,pandas as pd
C=Path('eq19d');D=Path('tmp19d')
z=np.load('tmp17/barre.npz');x=z['raw'];op=x[:,:,0];div=np.nan_to_num(x[:,:,5]);inc=div.cumsum(0)
q=np.load('tmp12/prices_TR.npz');days=pd.DatetimeIndex(q['dates']);cat=pd.Index(q['tickers'][:1848])
ok=(op>0)&(z['pc']>0)&np.isfinite(op)
ix=np.r_[np.load('tmp12/test_CM.npz')['ix'],len(days)-1]
v=pd.read_csv('tmp19c/scelte.csv.gz').query('n==2')[['j','paniere','mese','usa1','usa2','eq1','eq2']].copy()
v['t']=v.index%82
info=pd.read_csv('orig/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv',index_col='isin')
i=ix[v.t];f=ix[v.t+1];v['dal']=days[i];v['al']=days[f]
for n in '12':
 a=cat.get_indexer(v['eq'+n]);assert a.min()>=0 and np.all(ok[i,a]&ok[f,a])
 v['symbol'+n]=info.loc[v['eq'+n],'symbol'].to_numpy()
 v['r'+n]=(op[f,a]+inc[f,a]-inc[i,a])/op[i,a]-1
v['coppia']=(v.r1+v.r2)/2
v['divario']=v.coppia-v.r1
v['entrambi_giu']=(v.r1<0)&(v.r2<0)
v['recupero']=(v.r1<0)&(v.coppia>0)
v['danno']=(v.r1>0)&(v.coppia<0)
v['chip']=v.usa1.isin(['SMH','SOXX'])&v.usa2.isin(['SMH','SOXX'])
def corr(a,b,lo,hi):
 t=np.arange(max(1,lo+1),hi+1)
 t=t[ok[t,a]&ok[t,b]&ok[t-1,a]&ok[t-1,b]]
 r=lambda j:(op[t,j]+div[t,j])/op[t-1,j]-1
 return len(t),np.corrcoef(r(a),r(b))[0,1] if len(t)>=10 else np.nan
def stats(t,p,b):
 a=cat.get_loc(p);b=cat.get_loc(b)
 n,r=corr(a,b,ix[t]-61,ix[t]-1);m,s=corr(a,b,ix[t],ix[t+1])
 return n,r if n>=40 else np.nan,m,s
from functools import lru_cache
stats=lru_cache(None)(stats)
v[['n_pre','rho_pre','n_durante','rho_durante']]=np.array([stats(g.t,g.eq1,g.eq2) for g in v.itertuples()])
v.to_csv(D/'gambe.csv.gz',index=False,compression={'method':'gzip','mtime':0})
c=v[v.j==90]
for k in '12':
 a=pd.read_csv('eq19b/gambe.csv').query("n==2 and posizione=="+k)
 assert (a.tr.values==c['eq'+k].values).all()
 np.testing.assert_allclose(a.r_tr,c['r'+k],atol=1e-10)
c.to_csv(C/'coppie.csv',index=False)
def summary(g):
 a=g.r1;b=g.r2;r=g.coppia
 d={'mesi':len(g),'rho':a.corr(b),'primo_neg':(a<0).sum(),'secondo_pos_primo_neg':((a<0)&(b>0)).sum(),'recuperi':g.recupero.sum(),'danni':g.danno.sum(),'giu':g.entrambi_giu.sum(),'peggio':((a<0)&(b<a)).sum(),'meglio':(b>a).sum(),'pre':g.rho_pre.median(),'n_pre':g.rho_pre.count(),'durante':g.rho_durante.median(),'n_durante':g.rho_durante.count(),'chip':g.chip.sum()}
 for k,z in [('primo',a),('secondo',b),('coppia',r),('meta',a/2)]:
  d.update({k+'_media':z.mean(),k+'_sd':z.std(),k+'_composto':np.prod(1+z)-1,k+'_peggiori5':z.nsmallest(5).mean(),k+'_perdita':z[a<0].mean()})
 return pd.Series(d)
s=pd.DataFrame({j:summary(g) for j,g in v.groupby('j')}).T
s.to_csv(C/'panieri.csv',index_label='j')
print(pd.concat([s.loc[90],s.iloc[:90].median(),summary(c[c.chip]),summary(c[~c.chip])],axis=1).round(5))
print(c[['mese','usa1','usa2','symbol1','symbol2','r1','r2','coppia','rho_pre','rho_durante']].round(4).to_string(index=False))
print(c[c.recupero|c.danno].mese.values)
print('piu volatili',sum(s.iloc[:90].coppia_sd>s.iloc[:90].primo_sd),'piu ricchi',sum(s.iloc[:90].coppia_composto>s.iloc[:90].primo_composto))
