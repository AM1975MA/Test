"""Diagnosi accessoria. Leader dei 149 USA storici, traduzione sul catalogo locale."""
import sys,zipfile
sys.path.insert(0,'eq12')
from scelta import *
usa=pd.concat([pd.read_csv(x) for x in sorted((P/'u76/results/USA').glob('CANDIDATI_*.csv.gz'))])
usa=usa[usa.eligible&usa['rank'].notna()].sort_values(['date','rank'])
q=np.load('orig/Perseo_F29/evidence/USA_union.npz')
past=pd.DataFrame(q['close'],columns=q['names'],index=pd.DatetimeIndex(q['dates']))
assert len(past.columns)==149
with zipfile.ZipFile(next(Path('archive').resolve().rglob('OLC100_20261112_SOURCE_FINAL.zip'))) as z:
 def read(t):
  f=pd.read_csv(z.open('quotes/USA_'+t+'.csv'),parse_dates=['date'],index_col='date')
  return (f.adj_close*f.bridge_scale_only).where(f.Volume>0)
 past=pd.concat([past,pd.DataFrame({t:read(t) for t in past.columns})])
assert past.index.is_monotonic_increasing and past.index.is_unique
pc,rc=parentsC()
for m in M:
 raw=arrays(m);names=pd.Index(raw['names']);c=pd.DataFrame(raw['close'],columns=names,index=pd.DatetimeIndex(raw['dates']))
 src0=pd.read_csv(T/f'equivalenti{m}.csv',parse_dates=['formazione'])
 result=[]
 for row in src0.itertuples():
  d=row.formazione;mo=str(d)[:7]
  s=usa.loc[usa.date.str[:7]==mo].head(2)
  assert len(s)==2
  ids=rc[m][mo];ls=names[ids[:2]].tolist()
  lead=[None,None]
  if m!='USA' and pd.Timestamp(s[['score_date','known']].max().max())<d:
   lead,_=tracking(c[c.index<d].tail(400),past[past.index<d].tail(400),m,d,s.ticker.tolist(),names.isin(names[ids]))
  for i,t in enumerate(lead):
   if t is None or t==lead[1-i]:
    lead[i]=ls[i] if ls[i]!=lead[1-i] else next(x for x in names[ids] if x!=lead[1-i])
  assert lead[0]!=lead[1]
  result.append(names.get_indexer(lead))
 np.save(T/f'ampio{m}.npy',np.stack(result))
 print(m,flush=True)
