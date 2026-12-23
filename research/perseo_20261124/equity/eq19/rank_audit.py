"""Verification AFTER writing rank.csv, never used for fit, tuning or eligibility."""
from pathlib import Path
import pandas as pd,numpy as np,zipfile,io,json
T=Path('tmp19'); D=Path('eq19');K=['signal_date','ticker']
p=Path('orig/Perseo_F29/frozen/project/u76/results/USA')
r=pd.read_csv(T/'rank.csv')
h=pd.concat([pd.read_csv(x) for x in sorted(p.glob('CANDIDATI_*.csv.gz'))])
h=h[h.eligible&h['rank'].notna()&(h.date<'2026-11-02')].sort_values(['date','rank','ticker'])
out=[]
for d,a in r.groupby('date'):
 b=h[h.date==d]
 assert (a.known==d).sum()==0
 merged=a.merge(b,on=['date','ticker'],suffixes=['','_old'],validate='one_to_one')
 assert (merged.score_date==merged.score_date_old).all() and (merged.known==merged.known_old).all()
 ta=a.ticker.tolist();tb=b.ticker.tolist()
 out.append(dict(data=d,nuovi=len(a),storici=len(b),comuni=len(merged),rho=merged['rank'].corr(merged.rank_old,method='spearman'),esatti=(merged['rank']==merged.rank_old).sum(),nuova=' '.join(ta[:2]),archivio=' '.join(tb[:2]),primo=ta[0]==tb[0],comuni2=len(set(ta[:2])&set(tb[:2])),ordinata=ta[:2]==tb[:2],comuni10=len(set(ta[:10])&set(tb[:10]))))
o=pd.DataFrame(out)
o.to_csv(D/'rank_confronto.csv',index=False)
print(o.sum(numeric_only=True),o.rho.median(),o.rho.min(),o.comuni2.value_counts())
print(o[o.comuni2<2].head())
ext=pd.read_pickle(T/'rankext/USA_COMPACT.pkl')
for tag in ['COMPACT','HYBRID']:
 cols=json.loads(Path('u19/data/FEATURES.json').read_text())['RETURN' if tag=='COMPACT' else 'HYBRID']
 a=pd.read_pickle(T/f'rankext/USA_{tag}.pkl').query('signal_date<="2026-06-30"').sort_values(K)
 b=pd.read_pickle(f'u19/data/USA_{tag}.pkl').query('signal_date>="2026-01-01"').sort_values(K)
 assert len(a)==len(b)==894 and np.array_equal(a[K].values,b[K].values)
 np.testing.assert_array_equal(a[cols].values,b[cols].values)
