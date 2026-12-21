"""Verifica autonoma dei risultati esportati. Richiede solo NumPy e pandas."""
from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
O=Path(__file__).resolve().parent/'out'
def get(n):return pd.read_csv(O/n)
def verify():
 a=get('parita_conti.csv');assert len(a)==96 and a[['cagr_err','dd_err','order_err','stop_err']].abs().to_numpy().max()<1.e-10
 b=get('panieri.csv.gz');assert len(b)==900 and b.groupby(['market','pct']).tickers.nunique().eq(100).all()
 for _,g in b.groupby(['market','rep']):
  u,v,w=[set(z.split()) for z in g.sort_values('pct').tickers];assert u<v<w
 d=get('conti.csv.gz');d=pd.concat([d[d.r>0],get('post_conti.csv.gz'),get('pareggio.csv.gz')],ignore_index=True)
 assert not d.duplicated(['r','market','name','scenario']).any()
 y=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
 np.testing.assert_allclose((d.nav1/d.nav0)**(1/y)-1,d.cagr,atol=1.e-10,rtol=0.)
 s=get('confronti.csv')
 for row in s.itertuples():
  t=d[(d.name==row.name)&(d.scenario==row.scenario)];assert len(t)==900
  np.testing.assert_allclose([t.cagr.median(),t.cagr.quantile(.1),t.dd.quantile(.9)],[row.med,row.p10,row.dd90],atol=1.e-10,rtol=0.)
 z=get('incroci_900.csv.gz');p=get('senza_shock_900.csv.gz')
 assert len(z)==len(p)==10000 and z.rule.nunique()==p.rule.nunique()==10000
 assert z.iloc[0].rule=='BOTH|0|E0344' and p.iloc[0].rule=='NO_CLUSTER|0|E0344'
 assert np.isclose(p.med.max(),s.query("name=='POST' and scenario=='base'").med.item())
 assert get('scelta_630.csv').iloc[0]['name']=='STEP02'
 assert get('incroci_train.csv.gz').iloc[0].rule=='BOTH|0|E0244'
 for file in ['blocchi.csv','blocchi_post.csv']:
  assert get(file).notna().all().all()
 f=get('misti_comuni.csv')
 for row in get('cambio_comune.csv').query('usd_variation==0 and cost==0').itertuples():
  assert abs(f.loc[(f['mix']==row.mix)&(f.name==row.name)&(f.split=='all'),'med'].item()-row.med)<1.e-10
 assert get('layer.csv').id.nunique()==15
 c=pd.concat([get('audit_ordini.csv.gz'),get('audit_post.csv.gz')])
 assert len(c)==10800 and c.error.max()<1.e-6 and c[['qty_min','cash_min']].min().min()>-1.e-6
 print('Verificati 900 panieri, 96 controlli, 15 componenti, 20.000 configurazioni e misti.')
 print('Conti',len(c),'eseguiti',c.total.sum(),'in valutazione',c.period.sum(),'errore massimo',c.error.max())
 if (O.parent/'SHA256SUMS').exists():
  for line in (O.parent/'SHA256SUMS').read_text().splitlines():
   sha,rel=line.split('  ',1)
   with (O.parent/rel).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,rel
  print('Impronte del pacchetto verificate.')
if __name__=='__main__':verify()
