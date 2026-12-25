from pathlib import Path
import numpy as np,pandas as pd
P=Path('et209');rows=[]
for market in ['TR','USA','EU']:
 f=P if market=='TR' else P/market
 a=pd.read_csv(f/'conti.csv.gz');v=a.query('scenario=="base"')
 assert len(v)==91*34 and a.errore.max()<1e-5
 n=pd.read_csv(f/'interni.csv')
 assert n.gap_fit.min()>=5 and n.gap_val.min()>=5 and n.esterna.nunique()==55
 assert len(pd.read_csv(f/'audit.csv'))==65 and len(pd.read_csv(f/'audit_conti.csv'))==102
 risk=pd.read_csv(f/'rischio.csv.gz')
 for sty in ['P','V','U']:
  r=risk[risk.gestione==sty]
  if sty!='U':
   assert r.groupby(['paniere','data']).sigma_target.std().max()<1.e-10
  z=v[v.gestione==sty].set_index(['modello','paniere']).sort_index()
  ref=z.loc['R']
  for k in z.index.unique(0):
   t=z.loc[k];diff=t.cagr-ref.cagr;dd=t.dd-ref.dd
   rows.append([market,sty,k,t.cagr[0],diff[0],t.cagr[1:].median(),diff[1:].median(),(diff[1:]>1e-8).sum(),((diff[1:]>1e-8)&(dd[1:]<=1+1e-8)).sum(),t.dd[1:].median(),t.vol[1:].median()])
out=pd.DataFrame(rows,columns='area gestione modello cagr_catalogo delta_catalogo mediana delta vittorie con_dd calo vol'.split())
out.to_csv(P/'aree.csv',index=False)
print(out.query("modello in ('C','R','N','D','T','J') and gestione=='P'").round(2).to_string(index=False))
b=pd.read_csv(P/'bande.csv')
assert (b['inf']<0).all() and (b['sup']>0).all()
