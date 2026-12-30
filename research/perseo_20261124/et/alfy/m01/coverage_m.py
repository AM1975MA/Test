"""Coverage inventory on identity, date and universe keys alone. Never loads a realized outcome."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
P=Path('private');R=Path('results')
KEY=['market','view','H']
def archive():
 cols=KEY+['sid','date','asset','adv21','cluster_id']
 w=pd.read_parquet('../k01/private/history_input.parquet',columns=cols)
 assert len(w)==376696 and w.adv21.min()>=1000000
 assert not w.duplicated(KEY+['sid','asset']).any()
 w.to_parquet(P/'keys.parquet',compression='zstd',index=False)
def attach(keys,ids,funds):
 # A ticker must have a unique known series. Multiple symbols for a series are quarantined too.
 ids=ids.sort_values(['avail','filed','series','asset']).copy()
 by_t=ids.groupby('asset').series
 ids['ambiguous']=(ids.series!=by_t.transform('first')).groupby(ids.asset).cummax()
 by_s=ids.groupby('series').asset
 ids['reused']=(ids.asset!=by_s.transform('first')).groupby(ids.series).cummax()
 rev=ids.drop_duplicates(['series','avail'],keep='last')
 ids=ids.drop_duplicates(['asset','avail'],keep='last')
 k=keys.sort_values('date').copy()
 n=pd.merge_asof(k,ids[['asset','series','avail','filed','ambiguous','leveraged']],by='asset',left_on='date',right_on='avail',direction='backward')
 n=n.rename(columns={'avail':'id_date','filed':'id_filed'})
 n['series']=n.series.fillna('missing')
 n=pd.merge_asof(n,rev[['series','avail','asset','reused']].rename(columns={'asset':'reverse','avail':'reverse_date'}),by='series',left_on='date',right_on='reverse_date',direction='backward')
 n['identity']=n.asset.eq(n.reverse)&n.reused.eq(False)&n.ambiguous.eq(False)&n.leveraged.eq(False)
 # As versions arrive, prefer most recent period first. Never replace a newer period with a late correction to an older one.
 b=funds.sort_values(['avail','period','filed','accession']).copy()
 b=b[b.period.eq(b.groupby('series').period.cummax())]
 b=b[b.filed.eq(b.groupby(['series','period']).filed.cummax())].copy()
 b['conflict']=b.duplicated(['series','avail','period','filed'],keep=False)
 b=b.drop_duplicates(['series','avail'],keep='last')
 n=pd.merge_asof(n,b[['series','avail','filed','period','valid','conflict','accession','version']],by='series',left_on='date',right_on='avail',direction='backward')
 n['days']=(n.date-n.period).dt.days
 n['matched']=n.identity&n.valid.eq(True)&n.days.between(1,210)&n.conflict.eq(False)
 z=n[n.matched]
 assert (z.date>=z.id_date).all() and (z.date>=z.reverse_date).all() and (z.date>=z.avail).all()
 assert (z.date>z.filed).all() and (z.date>z.id_filed).all() and (z.date>=z.version).all()
 assert len(n)==len(keys)
 return n
def run():
 a=pd.read_parquet(P/'identities.parquet')
 b=pd.read_parquet(P/'nport.parquet')
 keys=pd.read_parquet(P/'keys.parquet')
 x=attach(keys[keys.market=='USA'],a,b)
 x.to_parquet(P/'mapping.parquet',index=False,compression='zstd')
 s=KEY+['sid','date']
 counts=keys.groupby(s).asset.size().rename('eligible').to_frame()
 m=x.groupby(s).agg(identified=('identity','sum'),matched=('matched','sum'))
 g=x[x.matched].groupby(s+['cluster_id']).size()
 peers=g[g>=2].groupby(level=list(range(len(s)))).size().rename('multi_groups')
 summary=counts.join(m).join(peers).reset_index()
 summary.loc[summary.market=='USA','multi_groups']=summary.loc[summary.market=='USA','multi_groups'].fillna(0)
 summary.to_csv(R/'coverage_by_date.csv',index=False)
 rows=[]
 for key,y in summary.groupby(KEY):
  f=dict(zip(KEY,key));v=y[y.matched>=20]
  h=f['H'];ids=v.sid.to_numpy()
  holds=(ids[None,:]+1+2*h<ids[:,None]).sum(1)>=20
  rows.append(dict(**f,scheduled=len(y),source='SEC' if key[0]=='USA' else 'UNAVAILABLE',id_observations=y.identified.sum(min_count=1),total=int(y.eligible.sum()),matched=y.matched.sum(min_count=1),first=v.date.min(),last=v.date.max(),sections=len(v),possible_test=int(holds.sum()),group_sections=int((v.multi_groups>=5).sum()),median_etf=v.matched.median()))
 out=pd.DataFrame(rows);out.to_csv(R/'coverage.csv',index=False)
 print(out[out.market=='USA'].to_string(index=False),flush=True)
 b=b[b.delay.between(1,210)]
 pd.DataFrame([dict(timely_before_validation=len(b),negative_sales=(b.sales<0).sum(),negative_redemptions=(b.redemptions<0).sum(),invalid=(~b.valid).sum(),matched_unique=x[x.matched].series.nunique(),report_age_at_signal=x.loc[x.matched,'days'].median(),filing_gap_at_signal=(x.loc[x.matched,'date']-x.loc[x.matched,'filed']).dt.days.median())]).to_csv(R/'mapping.csv',index=False)
if __name__=='__main__':
 import sys
 if '--archive' in sys.argv:archive()
 run()
