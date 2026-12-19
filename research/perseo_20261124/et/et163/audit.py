from pathlib import Path
import pandas as pd,numpy as np
from categories import classify
for m in ['USA','EU','TR']:
 for sub in ['','all','retro']:
  p=Path('et163')/sub
  l=pd.read_csv(p/f'legs_{m}.csv')
  if sub=='retro':tags=pd.read_csv(p/f'tags_{m}.csv').set_index('ticker').tag
  else:tags=pd.Series(classify(m,l.ticker.unique()),index=l.ticker.unique())
  assert l.ticker.map(tags).equals(l.sector)
  assert (l.loc[l.sector.eq('-'),'catalog_n']==0).all()
  s=pd.read_csv(p/f'summary_{m}.csv')
  if sub=='retro':
   daily=pd.read_csv(p/f'daily_{m}.csv')
   assert np.isclose(l.covered.sum(),daily.catalog_known.sum())
   if m=='TR':
    cat=pd.read_csv('inspect/inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
    semi=l.ticker.map(cat.broker_name).str.contains('Semiconductor',case=False,na=False)
    assert semi.any() and l[semi].sector.eq('tech').all()
  print(m,sub,round(s.loc[s.model.eq('catalog'),'coverage'].iloc[0]*100,2))
