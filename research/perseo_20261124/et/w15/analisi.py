from pathlib import Path
import numpy as np,pandas as pd,sys,math,gzip,csv,hashlib
sys.path.insert(0,'W14')
import segnali as s
from conto import sim,measures
B=Path('W15')
A='AR000';M='AM000';L='WF_liq';LM='mens_liq'
def cp(g):return tuple(x.copy() for x in g)
def innesto(g,y,k,end):
 for i,x in enumerate(g):x[k:end]=y[i][k:end]
def data(k):return str(s.d[k].date())
def setup(m):
 global g,rev,subs,inv,anni,dt,ref,ords
 raw=s.init(m);dt=s.d[s.a:s.b+1];anni=(dt[-1]-dt[0]).days/365.2425
 f=np.load(s.B/f'{m}_piani.npz')
 g={j:tuple(f[j+'_'+str(i)] for i in range(6)) for j in [A,M,L,'Ridge','SR000','SM000','DR000','DM000','LR000','LM000']}
 ref=np.load(s.B/f'{m}_nav.npz')
 ords=pd.read_csv(s.B/f'{m}_ordini.csv.gz',float_precision='round_trip')
 scores=pd.read_csv(s.B/f'{m}_interni.csv',float_precision='round_trip')
 sel=pd.read_csv(s.B/f'{m}_scelte.csv.gz').query('selettore=="WF_liq"')
 pool=[k+'R000' for k in 'ALDS']
 picks=scores.groupby(['formazione','modello']).score.min().unstack()[pool].idxmax(axis=1)
 assert list(picks)==list(sel.scelta) and list(picks.index)==list(sel.formazione)
 assert (scores.limite<scores.formazione).all() and list(sel.limite)==list(map(data,s.mo[47:81]))
 g[LM]=cp(g[M]);mock=cp(g[A]);g['noS']=cp(g[A])
 for k,end,code in zip(s.first[-34:],np.r_[s.first[-33:],s.n],picks):
  innesto(mock,g[code],k,end);innesto(g[LM],g[code.replace('R','M')],k,end)
  if code!='SR000':innesto(g['noS'],g[code],k,end)
 for x,y in zip(mock,g[L]):np.testing.assert_array_equal(x,y)
 rev={k:(end,None) for k,end in zip(s.ix,np.r_[s.ix[1:],s.n]) if s.a<=k<s.b and k not in s.first}
 subs={};inv={}
 for k,end in zip(s.ix,np.r_[s.ix[1:],s.n]):
  if s.a<=k<s.b:
   for j in np.flatnonzero(g[A][0][k]!=g[L][0][k]):
    (subs if g[L][0][k,j]<s.N else inv)[(k,j)]=(end,j)
 for x,y in zip(drop('politica',list(subs)+list(inv)),g['noS']):np.testing.assert_array_equal(x[s.a:s.b],y[s.a:s.b])
 g['noSub']=drop('sost',subs)
 assert len(rev)==(9 if m=='TR' else 0)
def drop(fam,events):
 if fam.startswith('rev'):
  t=A if fam=='rev' else L
  z=cp(g[t]);y=g[M if t==A else LM]
  for k in events:innesto(z,y,k,rev[k][0])
 else:
  z=cp(g[L])
  for k,j in events:
   end=(subs|inv)[k,j][0]
   z[0][k:end,j]=g[A][0][k:end,j]
 return z
def results(v):
 sh,so,score=measures(v)
 return dict(finale=v[-1],CAGR=(v[-1]/v[0])**(1/anni)-1,Sharpe=sh,Sortino=so,score=score,DD=min(v/np.maximum.accumulate(v)-1))
def check(v,f):
 k,j,d,p,c,_=map(np.asarray,zip(*f));u,cols=np.unique(j,return_inverse=True)
 h=np.zeros((len(v),len(u)));flow=np.zeros(len(v));flow[0]=10000
 np.add.at(h,(k-s.a+1,cols),d);np.add.at(flow,k-s.a+1,-d*p-c)
 h=h.cumsum(axis=0);assert h.min()>=0 and (10000+(-d*p-c).cumsum()).min()>-1e-6
 y=flow.cumsum()+(h*s.op[s.a:s.b+1,u]).sum(1)
 if s.div is not None:y+=(h*s.div[s.a:s.b+1,u]).sum(1).cumsum()
 err=abs(y-v).max();assert err<1e-6
 return err
def shap(fam,sc):
 setup('TR')
 ev=list(rev if fam=='rev' else subs)
 n=len(ev);assert n in (9,10)
 rows=[];full=(1<<n)-1
 for b in range(1<<n):
  omitted=[e for i,e in enumerate(ev) if not b>>i&1]
  z=drop(fam,omitted);v,f,*_=sim(z,s.a,s.b,sc)
  rows.append(dict(mask=b,**results(v),error=check(v,f),ordini=len(f),hash_nav=hashlib.sha256(v.tobytes()).hexdigest()))
  if b in [0,full]:
   expected=(A if fam=='rev' else L) if b else (M if fam=='rev' else 'noSub')
   np.testing.assert_array_equal(v,sim(g[expected],s.a,s.b,sc)[0])
 df=pd.DataFrame(rows);df.to_csv(B/f'coalizioni_{fam}_{sc}.csv',index=False)
 val=df[['finale','CAGR','Sharpe','Sortino']];out=[]
 for i,e in enumerate(ev):
  ix=[b for b in range(1<<n) if not b>>i&1]
  w=np.array([1/n/math.comb(n-1,b.bit_count()) for b in ix])
  dv=val.to_numpy()[np.array(ix)+(1<<i)]-val.to_numpy()[ix]
  out.append(dict(famiglia=fam,scenario=sc,data=data(e if fam=='rev' else e[0]),col=-1 if fam=='rev' else e[1],**dict(zip(val.columns,w@dv)),peso_positivo=w@(dv[:,1]>1.e-12)))
 out=pd.DataFrame(out);np.testing.assert_allclose(out[val.columns].sum(),val.iloc[-1]-val.iloc[0],atol=1.e-9)
 out.to_csv(B/f'shap_{fam}_{sc}.csv',index=False);print(fam,sc,len(df),'ok',flush=True)
if __name__=='__main__':shap(*sys.argv[1:])
