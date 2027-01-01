"""Verifica dei criteri sui due ritardi partendo direttamente dalle righe dei conti."""
from pathlib import Path
import pandas as pd,numpy as np
p=Path('private')
d=pd.concat([pd.read_csv(p/s) for s in ('conti.csv','nuovi.csv')],ignore_index=True)
assert len(d)==7254
x=d.pivot(index=['area','gruppo','scenario'],columns='regola',values='finale')
assert x.shape==(558,13) and x.notna().all().all()
z=d[d.regola=='Z'].set_index(['area','gruppo','scenario'])
a=d[d.regola!='Z'].copy().join(z[['stallo','ordinari','picchi','finale']],on=['area','gruppo','scenario'],rsuffix='_b')
a['ok']=(a.n_picchi>0)&(a.stallo<a.stallo_b)&(a.ordinari>a.ordinari_b+1e-8)&(a.picchi>=a.picchi_b-1e-8)&(a.finale>=a.finale_b-1e-6)
a['rigoroso']=a.ok&(a.persi==0)
u=a[a.scenario.isin(['c1','c2'])].groupby(['area','gruppo','regola'])[['ok','rigoroso']].all().reset_index()
assert not u[u.gruppo=='FULL'].ok.any()
assert u[(u.gruppo!='FULL')&(u.regola=='IF')].rigoroso.sum()==2
r=a[(a.regola=='IF')&(a.scenario=='c1')&(a.gruppo!='FULL')]
assert (r.n_picchi>0).sum()==59 and r.ok.sum()==5 and r.rigoroso.sum()==4
assert not u[u.regola.isin(['Conferma','Breve','Divergenza'])].rigoroso.any()
print('Conti',len(d),'confronti',len(a),'controlli superati')
print(u[(u.regola=='IF')&u.rigoroso].to_string(index=False))
