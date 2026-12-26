"""W08. Ricalcola i 25 campi U75 e le istruzioni attive per U90. Da root."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
from zipfile import ZipFile

B=Path('W08/u75'); S=B/'src'; L=B/'lib'; P=Path('orig/Perseo_F29/frozen/project')
sys.path[:0]=[str(P/'u74'),str(P/'u75')]
from studio import read
import coppia
from dati import BM,measure
J=pd.Timestamp('2026-07-01');END=pd.Timestamp('2026-11-02')
U44=next(Path('W08/stati/archives/ETF').glob('PERSEO_U44_*.zip'))
MAP=S/'RACCORDO_ISIN.csv.gz'
coppia.read=lambda p,**kw:read(MAP if str(p).endswith('RACCORDO_ISIN.csv.gz') else p,**kw)
def dated(f):return read(f,parse_dates=['date'])
def instruments(m):
 if m=='TR':
  t=read(P/'u64/results/CATALOGO_TR.csv').set_index('isin')
  assert t.index.is_unique
  f=t.family.to_dict();return {k:('fam',v) if pd.notna(v) else ('isin',k) for k,v in f.items()}
 t=read(P/'u69/FAMIGLIE.csv').query("market==@m")
 k=t.dropna(subset=['isin','family']).groupby('isin').family
 assert (k.nunique()<=1).all()
 back=k.first().to_dict()
 return {r.ticker:('fam',a) if pd.notna(a) else ('isin',r.isin) if pd.notna(r.isin) else ('ticker',r.ticker)
  for r in t.itertuples() for a in [r.family if pd.notna(r.family) else back.get(r.isin)]}
def data(m):
 code=Path('usa/results/usa.csv.gz') if m=='USA' else Path('scores/output/prova')/(m+'_score.csv.gz')
 scores=read(code,parse_dates=['signal_date']).dropna(subset=['score'])
 assert not scores.duplicated(['signal_date','ticker']).any()
 table={d:q.sort_values(['score','ticker'],ascending=[False,True]).ticker.head(10).tolist() for d,q in scores.groupby('signal_date')}
 stamps=pd.DatetimeIndex(sorted(table))
 def top(d):
  k=stamps[stamps.searchsorted(d)-1]
  assert k<d and (d-k).days<=7 and len(table[k])==10
  hist=scores.loc[scores.signal_date<d]
  last=hist.signal_date.max()
  assert last==k and hist.loc[hist.signal_date==last].sort_values(['score','ticker'],ascending=[False,True]).ticker.head(10).tolist()==table[k]
  return k,table[k]
 plans=[];nav={}
 tail=Path('W08/stati/tail')
 for fee in (15,30):
  tag=m+str(fee)
  nav[fee]=dated(tail/f'nav_{tag}.csv').set_index('date').nav.loc[:END]
  if m=='USA' and '--continuo' not in sys.argv:
   post=dated(tail/f'fase_{tag}.csv').set_index('date').nav.loc[:END]
   before=nav[fee].loc[:J]
   assert post.index[0]==J and post.iloc[0]==1
   nav[fee]=pd.concat([before,before.iloc[-1]*post.iloc[1:]])
  model=dated(tail/f'coppie_{tag}.csv')
  if m=='EU':cover=dated(tail/'copertura_EU.csv').set_index('date')
  if m=='TR':states=dated(tail/f'stati_{tag}.csv.gz').query('target>1.e-12')
  for row in model.itertuples():
   d=row.date
   if d>END:continue
   a,b=row.a,row.b
   source='U44_W08'
   if d>=J:
    if m=='EU':
     a,b=cover.loc[d,['first','second']];source='U56_W08'
    if m=='TR':
     names=sorted(states.loc[states.date==d,'ticker'])
     a,b=names if len(names)==2 else (np.nan,np.nan);source='U59_W08'
   plans.append([m,fee,d,a,b,source])
 p=pd.DataFrame(plans,columns='market bps date a b origine'.split())
 assert len(p)==166 and not p.duplicated(['bps','date']).any()
 return p,nav,top
def calc(m,r,px,local,ids):
 d=r.date
 c=px.iloc[:px.index.searchsorted(d)]
 z=measure(c,r,m)
 z['corr']=np.nan
 if pd.notna(r.a):
  rets=c[[r.a,r.b]].tail(64).pct_change(fill_method=None).iloc[1:].dropna()
  if len(rets)>=50 and rets.std().min()>0:z['corr']=rets.corr().iloc[0,1]
 lk,names=local(d)
 assert lk<=z['known']<d
 groups=set(ids[t] for t in names)
 valid=lambda t:pd.notna(t) and ids[t] in groups
 a,b=valid(r.a),valid(r.b)
 return dict(**z,local_known=lk,families_top10=len(groups),local_a=a,local_b=b,
             confirmed=a and b and ids[r.a]!=ids[r.b],confirmed_exact=r.a in names and r.b in names,top10='|'.join(names))
def fit(z,complete):
 f=complete[(complete.bps==z.bps)&(complete.market!=z.market)&(complete.end<z.known)]
 spans=f.date.dt.to_period('M'); n=spans.nunique();pred=np.nan
 args=[z.relative_z,z.log_ratio,z.residual_corr]
 if z.corr>=.8 and n>=12 and f.market.nunique()==2 and np.isfinite(args).all():
  X=np.column_stack([np.ones(len(f)),f[vars_x].clip(-2,2)])
  w=1/spans.map(spans.value_counts()).to_numpy()
  coef=np.linalg.solve((X*w[:,None]).T@X+8*np.eye(4),X.T@(w*f.y.to_numpy()))
  pred=np.r_[1.,np.clip(args,-2,2)]@coef
 return dict(training_months=n,training_rows=len(f),latest_training_end=f.end.max(),train_markets='|'.join(sorted(f.market.unique())),estimate=pred)
def targets(f):
 reserve=(f['corr']>=.8)&~f.confirmed&f.broad_trend.notna()
 return np.where(reserve,.5,1.),np.where(reserve&(f.broad_trend>0),.5,0.)
rows=[];marks=[];vars_x=['relative_z','log_ratio','residual_corr']
for m in ('TR','USA','EU'):
 p,nav,top=data(m)
 ids=instruments(m)
 names=sorted(set(p.a.dropna())|set(p.b.dropna())|{BM[m]})
 px=coppia.closes(L,m,names,nav[15])
 assert px.index.is_unique and px.index.is_monotonic_increasing
 for r in p.itertuples(index=False):
  out=calc(m,r,px,top,ids)
  # Finestra locale e prezzi troncati separatamente. La rosa è ricalcolata sui punteggi fino al giorno noto.
  before=px.loc[:out['known']]
  other=calc(m,r,before,top,ids)
  pd.testing.assert_series_equal(pd.Series(out),pd.Series(other))
  rows.append(dict(**r._asdict(),**out))
 for fee,days in p.groupby('bps'):
  dates=days.date.sort_values().tolist()
  for a,b in zip(dates,dates[1:]):
   ret=nav[fee].at[b]/nav[fee].at[a]-1
   marks.append(dict(market=m,bps=fee,date=a,end=b,y=np.log1p(ret/2)-np.log1p(ret)))
 print(m,'ok',flush=True)
z=pd.DataFrame(rows)
labeled=z.merge(pd.DataFrame(marks),on=['market','bps','date'],validate='one_to_one')
complete=labeled[labeled['corr']>=.8].dropna(subset=vars_x+['y','end'])
ans=[]
for r in z.itertuples():
 a=fit(r,complete)
 b=fit(r,complete[complete.end<r.known])
 pd.testing.assert_series_equal(pd.Series(a),pd.Series(b))
 ans.append(a)
z=z.join(pd.DataFrame(ans));z['target'],z['benchmark']=targets(z)
assert (z.latest_training_end.isna() | (z.latest_training_end<z.known)).all()
# Solo qui si apre il confronto W06.
ref=read('W06/ingressi/U75.csv',parse_dates=['date','known','local_known','latest_training_end'])
ref['target'],ref['benchmark']=targets(ref)
keys=['market','bps','date']
ref=ref.set_index(keys).sort_index();z=z.set_index(keys).sort_index()
assert ref.index.equals(z.index) and len(z)==498
bad={};err={}
for col in ref.columns:
 if ref[col].dtype.kind=='f':
  err[col]=abs(z[col]-ref[col]);bad[col]=~np.isclose(ref[col],z[col],atol=1.e-10,rtol=0,equal_nan=True)
 else:bad[col]=(ref[col].fillna('')!=z[col].fillna(''))&~(ref[col].isna()&z[col].isna())
diff=pd.DataFrame(bad,index=z.index)
err=pd.DataFrame(err,index=z.index)
print('difformita',diff.sum().to_dict(),err.max().to_dict())
print(diff[diff.any(axis=1)].head())
if diff.any().any():
 for col in diff:
  if diff[col].any():print(col,z[col].compare(ref[col]).head())
z.to_csv(B/'segnali.csv.gz',compression={'method':'gzip','mtime':0},float_format='%.14g')
diff.to_csv(B/'scarti.csv')
stats=[]
for phase,end in [('conto',END),('compreso_novembre',END+pd.Timedelta(days=1))]:
 for (m,fee),t in z.reset_index().groupby(['market','bps']):
  t=t[t.date<end].sort_values('date');ix=pd.MultiIndex.from_frame(t[keys]);u=diff.loc[ix]
  reserve=t.target.eq(.5)
  stats.append(dict(periodo=phase,area=m,bps=fee,n=len(t),coppie=t.a.notna().sum(),corr_disponibile=t['corr'].notna().sum(),
    concentrazioni=t['corr'].ge(.8).sum(),esenzioni=(t['corr'].ge(.8)&t.confirmed).sum(),senza_trend=(t['corr'].ge(.8)&~t.confirmed&t.broad_trend.isna()).sum(),riserva=reserve.sum(),
    riserva_indice=t.benchmark.eq(.5).sum(),riserva_cash=(reserve&t.benchmark.eq(0)).sum(),
    conferme=t.confirmed.sum(),stima=t.estimate.notna().sum(),anticipo_locale=(t.local_known<t.known).sum(),
    scarti_piani=u[['a','b']].any(axis=1).sum(),scarti_top10=u.top10.sum(),scarti_riserva=u[['target','benchmark']].any(axis=1).sum(),
    scarti_totali=u.any(axis=1).sum(),errore_massimo=err.loc[ix].max().max()))
pd.DataFrame(stats).to_csv(B/'sintesi.csv',index=False)
if '--continuo' in sys.argv:
 assert diff.estimate.sum()==6 and not diff.drop(columns='estimate').any().any()
else:assert not diff.any().any()
