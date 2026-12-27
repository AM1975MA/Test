import sys,numpy as np,pandas as pd
import segnali as s
from conto import sim,measures
def run(m):
 raw=s.init(m);s.control(m);lib=s.make(m,raw)
 rows=[];stats=[];scelte=[];outs=[];trades=[];events=[];bad=[];vals={};prefix=[]
 cuts=s.mo[47:81];ticks=s.first[-34:];train=s.mo[27]
 for key in s.codes:
  for sc in list(s.scen)[:3]:
   v,f,*_=sim(lib[key],train,cuts[-1],sc)
   for i,cut in enumerate(cuts):
    assert cut<s.mo[i+48]-5
    vv=v[:cut-train+1];x,y,z=measures(vv)
    rows.append([m,s.d[ticks[i]],s.d[cut],key,sc,x,y,z])
    if i in (0,16):
     v0,f0,*_=sim(lib[key],train,cut,sc)
     np.testing.assert_array_equal(v0,vv);assert f0==[r for r in f if r[0]<cut]
     prefix.append([m,key,sc,s.d[cut],len(v0),len(f0)])
 scores=pd.DataFrame(rows,columns='area formazione limite modello scenario Sharpe Sortino score'.split())
 assert np.isfinite(scores.score).all()
 scores.to_csv(s.B/f'{m}_interni.csv',index=False)
 mat=scores.groupby(['formazione','modello']).score.min().unstack()[s.codes]
 for name,pool in [('WF',s.codes),('WF_liq',[x for x in s.codes if x[1:]=='R000']),('WF_rev',[x for x in s.codes if x[2:]=='000'])]:
  pick=mat[pool].idxmax(axis=1)
  g=tuple(x.copy() for x in lib[s.base])
  for i,key in enumerate(pick):
   t=ticks[i];end=ticks[i+1] if i<33 else s.n
   for x,y in zip(g,lib[key]):x[t:end]=y[t:end]
   scelte.append([m,name,s.d[t],s.d[cuts[i]],key,mat.iloc[i][key]])
  lib[name]=g
 lib['libere']=lib[s.base]
 np.savez_compressed(s.B/f'{m}_piani.npz',**{k+'_'+str(i):x for k,t in lib.items() for i,x in enumerate(t)})
 for key,g in lib.items():
  for sc in s.scen:
   if key=='libere' and sc=='consuntivo':continue
   v,f,e,bad0,extra=sim(g,s.a,s.b,sc,key!='libere')
   vals[key+'_'+sc]=v
   for dest,src in [(trades,f),(events,e),(bad,bad0)]:dest.extend((key,sc,*x) for x in src)
   sh,so,score=measures(v)
   stats.append(dict(area=m,modello=key,scenario=sc,finale=v[-1],CAGR=(v[-1]/v[0])**(365.2425/(s.d[s.b]-s.d[s.a]).days)-1,Sharpe=sh,Sortino=so,score=score,DD=min(v/np.maximum.accumulate(v)-1),**extra))
 np.savez_compressed(s.B/f'{m}_nav.npz',**vals)
 pd.DataFrame(stats).to_csv(s.B/f'{m}_conti.csv',index=False)
 for label,rs,cols in [('ordini',trades,'modello scenario k j delta prezzo costo tipo'),('limiti',events,'modello scenario k j richiesto eseguito_assoluto tipo limite'),('anomali',bad,'modello scenario k j assoluto volume'),('scelte',scelte,'area selettore formazione limite scelta score'),('prefissi',prefix,'area modello scenario limite nav ordini')]:
  pd.DataFrame(rs,columns=cols.split()).to_csv(s.B/f'{m}_{label}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 print(m,'OK',len(stats),len(trades),flush=True)
if __name__=='__main__':run(sys.argv[1])
