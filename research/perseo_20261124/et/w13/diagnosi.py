from pathlib import Path
import pandas as pd,numpy as np
B=Path('W13');rows=[]
for p in [B,B/'supp']:
 for m in ['TR','USA','EU']:
  f=pd.read_csv(p/f'{m}_mesi.csv')
  s=pd.read_csv(p/f'{m}_scelte.csv')
  s['mese']=s.mese.str[:7]
  for scenario in ['base','combinato']:
   a=f[f.scenario==scenario].pivot(index='mese',columns='modello',values='logret')
   for k in ['WF','WF_H']+(['WF_O'] if p!=B else []):
    ref='OHE' if k=='WF_O' else 'HE'
    z=s[s.modello==k].set_index('mese').scelta
    for t in a.index:
     rows.append([m,p.name,scenario,t,k,ref,z[t],a.at[t,k],a.at[t,ref],a.at[t,k]-a.at[t,ref]])
pd.DataFrame(rows,columns='area prova scenario mese selettore riferimento scelta log_sel log_rif differenza'.split()).to_csv(B/'divergenze.csv',index=False)
a=pd.read_csv(B/'divergenze.csv')
print(a.query("area=='TR' and scenario=='base' and selettore=='WF' and prova=='W13'").nsmallest(5,'differenza'))
