from pathlib import Path
import pandas as pd,numpy as np
T=Path('tmp18');R=Path('eq18')
x=pd.read_csv(T/'divergenze.csv')
f=pd.read_csv(T/'ordini.csv.gz');q=pd.read_csv(T/'conti.csv');g=pd.read_csv(T/'vuoti.csv')
assert len(q)==1638 and q.errore.max()<2e-6 and len(f)==q[q.catena=='base18'].ordini.sum()
assert not len(f.merge(g.query("area=='TR'"),on=['codice','data']))
d=pd.read_csv('tmp17/conflitti.csv').query("tipo=='da verificare' and area=='TR'")
h=f.merge(d,on=['codice','data']);assert len(h)==12 and h.symbol.eq('UBUD.DE').all() and (h.qta>0).all() and not (h.paniere==0).any()
print('ordini',len(f),f.groupby('regola').size(),h.groupby('regola').paniere.unique())
a=pd.read_csv(T/'ordini_ubud.csv.gz').merge(d,on=['codice','data']);h.merge(a,on=['codice','paniere','data','regola']).to_csv(T/'ordini_controversi.csv',index=False)
assert not q.duplicated(['catena','regola','paniere']).any()
ref=q[q.catena=='base18'].set_index(['regola','paniere']).sort_index()
rows=[];details=[]
for k,v in q.groupby('catena'):
 t=v.set_index(['regola','paniere']).sort_index()
 for col in ['cagr','dd','ordini','finale','stop','costi']:
  if k in ['21ago','nominali']:np.testing.assert_allclose(t[col],ref[col],rtol=0,atol=1.e-9)
  if k in ['altre','tutte']:np.testing.assert_allclose(t[col],q[q.catena=='soloUBUD'].set_index(['regola','paniere']).sort_index()[col],rtol=0,atol=1.e-9)
 for j in 'HCG':
  m=t.loc[j];r=ref.loc[j];a=m.loc[0];b=m.drop(0);delta=b.cagr-r.drop(0).cagr
  rows.append([j,k,a.cagr,a.dd,a.ordini,b.cagr.median(),(abs(delta)>1e-10).sum(),delta.min(),delta.max(),max(abs(b.dd-r.drop(0).dd)),(b.ordini!=r.drop(0).ordini).sum()])
  if k=='soloUBUD':
   for i in delta[abs(delta)>1e-10].index:details.append([j,i,r.cagr[i],b.cagr[i],delta[i],b.finale[i]-r.finale[i],b.dd[i]-r.dd[i]])
pd.DataFrame(rows,columns='regola prova CAGR_catalogo DD_catalogo ordini_catalogo mediana90 variazioni_CAGR minimo massimo max_delta_DD_assoluto variazioni_ordini'.split()).to_csv(R/'conti.csv',index=False)
w=pd.DataFrame(details,columns='regola paniere prima dopo delta differenza_EUR delta_DD'.split());print(w);w.to_csv(R/'impatto.csv',index=False)
assert len(w)==12 and set(w.paniere)==set(h.paniere)
print(x.esito.value_counts(),len(x),len(f),q.errore.max());print(x.loc[x.proposta.eq(True)].data.min())
print(x.groupby('gruppo').size())
print(x[['diff_o','diff_c','diff_v']].sum())
