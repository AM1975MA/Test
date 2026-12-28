from pathlib import Path
import numpy as np,pandas as pd
p=Path('W25/privato');r=Path('W25/riepiloghi')
df=pd.read_csv(p/'stress.csv');agg=[]
for rem in ['nessuna','K','O','KO']:
 path=p if rem=='nessuna' else p/rem
 for file in sorted(path.glob('conti_*.npz')):
  _,g,m=file.stem.split('_')
  with np.load(file) as a:
   d=pd.DatetimeIndex(a['dates']);start=int(a['start']);end=len(d)-1;mo=a['mo']
   yr=(d[end]-d[start]).days/365.2425
   for k in ['D','XB','R']:
    for sc in (['base','ritardo','prima','volume','costi','severo'] if rem=='nessuna' else ['base','ritardo']):
     v=a[k+'_'+sc]
     agg.append([rem,g,m,sc,k,100*((v[-1]/10000)**(1/yr)-1),100*((v[mo[24]]/10000)**(365.2425/(d[start+mo[24]]-d[start]).days)-1),100*(v[-1]/v[mo[24]]-1),100*((v/np.maximum.accumulate(v)).min()-1)])
f=pd.concat([pd.DataFrame(agg,columns='esclusi g area sc k CAGR prima nel26 dd'.split()),df.assign(esclusi='nessuna')])
f['insieme']=np.where(f.g=='FULL','intero','panieri')
f.to_csv(p/'simulazioni.csv',index=False)
rows=[]
for key,z in f.groupby(['area','insieme','esclusi','sc']):
 q=z.set_index(['k','g']).sort_index()
 for k in ['D','XB','R']:
  a=q.loc[k];b=q.loc['R']
  rows.append([*key,k,*a[['CAGR','prima','nel26','dd']].median(),*(a[['CAGR','prima','nel26','dd']]-b[['CAGR','prima','nel26','dd']]).median(),sum(a.CAGR>b.CAGR),sum(a.nel26>b.nel26),a.parziali.sum(),a.stop_rinviati.sum(),a.pendenti.sum()])
x=pd.DataFrame(rows,columns='area insieme esclusi sc k CAGR pre26 nel26 dd delta dpre d26 ddd vinti vinti26 parziali rinvii pendenti'.split())
x.to_csv(r/'ricalcoli.csv',index=False,float_format='%.10g')
print(x.query("area=='TR' and insieme=='panieri' and k!='R'").round(2).to_string(index=False))
