import segnali as s
import pandas as pd,numpy as np,sys
from conto import sim,measures
def go(m):
 s.init(m)
 s.decile=pd.DataFrame(s.vol).fillna(0.).clip(lower=0).rolling(20).quantile(.10).shift().to_numpy()
 p=np.load(s.B/f'{m}_piani.npz')
 orig=list(s.scen)[:4]
 for sc in orig:
  s.scen[sc+'_V']=(*s.scen[sc][:-1],True)
 rows=[];nav={};fills=[];an=[];ev=[]
 for name in ['AR000','SR000','WF_liq','WF']:
  g=tuple(p[f'{name}_{i}'] for i in range(6))
  for prudent in [False,True]:
   for sc in s.scen:
    if sc=='consuntivo' or (not prudent and sc in orig):continue
    v,f,e,bad,x=sim(g,s.a,s.b,sc,prudent=prudent)
    key=('Q_' if prudent else '')+name
    nav[key+'_'+sc]=v
    sh,so,score=measures(v)
    rows.append(dict(area=m,modello=key,scenario=sc,finale=v[-1],CAGR=(v[-1]/v[0])**(365.2425/(s.d[s.b]-s.d[s.a]).days)-1,Sharpe=sh,Sortino=so,score=score,DD=min(v/np.maximum.accumulate(v)-1),**x))
    for dest,rec in [(fills,f),(an,bad),(ev,e)]:dest.extend((key,sc,*z) for z in rec)
 pd.DataFrame(rows).to_csv(s.B/f'{m}_coda.csv',index=False)
 np.savez_compressed(s.B/f'{m}_coda_nav.npz',**nav)
 for label,rs,cols in [('ordini',fills,'modello scenario k j delta prezzo costo tipo'),('limiti',ev,'modello scenario k j richiesto eseguito_assoluto tipo limite'),('anomali',an,'modello scenario k j assoluto volume')]:
  pd.DataFrame(rs,columns=cols.split()).to_csv(s.B/f'{m}_coda_{label}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 print(m,'coda OK')
if __name__=='__main__':go(sys.argv[1])
