import pandas as pd,numpy as np
from pathlib import Path
a=pd.read_csv('privati/tutti.csv');assert len(a)==5976 and a.scarto_max.max()<1e-7
s=a.query("gruppo=='FULL'").copy();s.drop(columns=['gruppo']).to_csv('out/cataloghi.csv',index=False,float_format='%.10g')
idx=['area','modello','scenario','gruppo'];k=a.query("gruppo!='FULL'").set_index(idx)
rows=[]
for case in ['Q','D','P','QD','QP','DP','QDP']:
 x=k[k.prova==case];b=k[k.prova=='G7'];assert x.index.equals(b.index)
 v=pd.DataFrame(dict(saldo=100*(x.finale/b.finale-1),calo=x.calo-b.calo,residuo=x.ponderato_pct-b.ponderato_pct,uscite=x.incomplete-b.incomplete))
 for key,d in v.groupby(level=idx[:3],sort=False):
  assert len(d)==30;keep=(d.saldo>0)&(d.residuo<0);both=keep.values.reshape(-1,2).all(1)
  rows.append(dict(area=key[0],modello=key[1],scenario=key[2],prova=case,saldi_migliori=(d.saldo>0).sum(),var_mediana_pct=d.saldo.median(),min_pct=d.saldo.min(),max_pct=d.saldo.max(),calo_minore=(d.calo>0).sum(),residuo_minore=(d.residuo<0).sum(),diff_residuo_mediana_pp=d.residuo.median(),incomplete_minori=(d.uscite<0).sum(),entrambi=keep.sum(),coppie_entrambi=both.sum()))
r=pd.DataFrame(rows);r.to_csv('out/meta.csv',index=False,float_format='%.9g')
print(r.query("modello=='Z' and ((area=='TR' and prova in ['P','DP','QDP']) or (area!='TR' and prova=='QDP' and scenario=='c1'))")[['area','scenario','prova','saldi_migliori','var_mediana_pct','residuo_minore','entrambi','coppie_entrambi']].round(2).to_string(index=False))
print(s.query("modello=='Z' and prova in ['G7','QDP','P','DP'] and scenario=='c1'")[['area','prova','finale','incomplete','ponderato_pct','senza_migliori3_pct']].round(2).to_string(index=False))
