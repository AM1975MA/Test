"""Solo pesi del modello X, indice 4. Le altre colonne sono ereditate, non simulate."""
from pathlib import Path
import numpy as np,pandas as pd,shutil
T=Path('tmp204');T.mkdir(exist_ok=True)
O=Path('et204/out');O.mkdir(exist_ok=True)
def genera(m):
 p=np.load(f'tmp203/piani_{m}.npz');a=np.load(f'tmp202b/lista_{m}.npz');q=np.load(f'tmp/prices_{m}.npz')
 src=np.r_[0:91,182:273,182:273,182:273]
 x={k:p[k][src] if k in ('w','ids','mode','alert','r') else p[k] for k in p.files}
 d=q['dates'];n=len(d);N=len(a['tickers']);assert (d==a['dates']).all() and (a['tickers']==q['tickers'][:-2]).all()
 np.savez_compressed(T/f'lista_{m}.npz',mask=np.ones((4,n,N),bool),**{k:a[k] for k in ('ks','dates','tickers','sospesa')})
 cl=q['C'][:,:N];valid=q['observed'][:,:N].astype(bool)&np.isfinite(cl)&(cl>0)
 log=np.log(np.where(valid,cl,np.nan));r=np.diff(log,axis=0,prepend=np.nan)
 ks=a['ks'];susp=a['sospesa'];score=a['score'];ok=a['Q'].astype(bool)&(a['n']>=12)&np.isfinite(score)
 ix=x['ix'];ix=ix[ix>=x['mesi'][24]]
 ids=x['ids'][91:182,4];w=x['w'][91:182,4];rows=[]
 for k,h in zip(ix,np.r_[ix[1:],n]):
  assert (ids[:,k:h]==ids[:,k:k+1]).all()
  last=np.flatnonzero((ks<=k)&~susp);pct=np.full(N+2,.5)
  z=-1
  if len(last):
   z=last[-1];assert a['ultimo_esito'][z]<k
   keep=ok[z];pos=np.flatnonzero(keep)
   if len(pos):pct[pos]=(pd.Series(score[z,keep]).rank().to_numpy()-.5)/len(pos)
  for j in range(91):
   pair=ids[j,k];u=pct[pair];v=w[j,k:h]
   breaks=np.r_[0,np.flatnonzero((np.diff(v,axis=0)!=0).any(1))+1,h-k]
   for l,b in zip(breaks,breaks[1:]):
    w0=v[l];take=w0>0
    assert (pair[take]<N).all()
    raw=r[k-63:k,pair[take]];raw=raw[np.isfinite(raw).all(1)]
    for idx,lab in [(2,'V'),(3,'F')]:
     a1=w0.copy()
     if lab=='F' and take.sum()>1 and u[0]!=u[1]:
      a1*=.8+.4*u;a1*=w0.sum()/a1.sum()
     vol=(raw@a1[take]).std(ddof=1)*np.sqrt(252) if len(raw)>=45 else np.nan
     scale=.5 if not np.isfinite(vol) else (.2/vol if vol>.2 else 1.)
     adj=a1*scale
     assert adj.sum()<=w0.sum()+1e-12
     x['w'][91*idx+j,4,k+l:k+b]=adj
     rows.append([m,lab,j,k,k+l,k+b,z,len(raw),*pair,*u,*w0,vol,scale,*adj])
 np.savez_compressed(T/f'piani_{m}.npz',**x)
 print(m,len(ix),len(rows),flush=True)
 return rows
if __name__=='__main__':
 shutil.copyfile('tmp203/olc.npz',T/'olc.npz')
 df=pd.DataFrame([y for m in ['TR','EU','USA'] for y in genera(m)],columns='area variante j piano inizio fineEsclusa lettura validi id0 id1 p0 p1 c0 c1 vol scala w0 w1'.split())
 df.to_csv(T/'dimensionamento.csv',index=False,float_format='%.14g')
 df['gruppo']=np.where(df.j==90,'catalogo','panieri')
 df['ridotto']=df.scala<1
 df['modificato']=((df.w0-df.c0).abs()+(df.w1-df.c1).abs())>1e-10
 df['corto']=df.validi<45
 df['investito']=df.w0+df.w1
 df['prima']=df.c0+df.c1
 df.query('piano==inizio').groupby(['area','variante','gruppo']).agg(piani=('j','size'),tagli=('ridotto','sum'),cambi=('modificato','sum'),corti=('corto','sum'),minimo=('validi','min'),pesoC=('prima','mean'),peso=('investito','mean')).to_csv(O/'dimensionamento.csv',float_format='%.12g')
