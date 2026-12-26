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
 f=dated(S/f'u60_NAV_{m}.csv.gz').query("role=='U44' and layer=='U44_COMPLETO' and lag==0 and confirm==0 and slip==0")
 if m=='USA':
  with ZipFile(U44) as z:
   g=dated(z.open('u44_veto/results/NAV.csv')).query("phase=='POST_LUGLIO' and model=='RICCO'").rename(columns={'cost':'bps'})
   acts=dated(z.open('u44_veto/results/AZIONI.csv')).query("phase=='POST_LUGLIO' and model=='RICCO'")
 else:g=dated(S/('u59_NAV.csv' if m=='TR' else 'u56_NAV.csv')).query("rule=='U44' and lag==0 and confirm==0 and slip==0")
 h=dated(S/f'SLOT_{m}.csv.gz').query("role=='A'")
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
 if m=='USA':
  with ZipFile(next(L.rglob('OLC100_FORWARD_TOP2*.zip'))) as arc:
   follow=read(arc.open('OLC100_FORWARD_TOP2_20261112/USA_OLC19_CONTEXTUAL_FORWARD_TOP2.csv'),parse_dates=['signal_date']).set_index('signal_date').sort_index()
 elif m=='EU':post=dated(S/'COPERTURA_RANKING_U44.csv').set_index('date')
 else:post=dated(S/'COPERTURA_U51.csv').set_index('date')
 plans=[];nav={}
 for fee in (15,30):
  old=f[f.bps==fee].set_index('date').nav.sort_index()
  new=g[g.bps==fee].set_index('date').nav.sort_index()
  assert old.index[-1]==J==new.index[0]
  st=Path('W08/stati/priv')
  u44=dated(st/f'nav_{m}{fee}.csv').set_index('date').nav
  assert u44.index.equals(old.index)
  np.testing.assert_allclose(u44,old,atol=1.e-10,rtol=0)
  nav[fee]=pd.concat([u44,u44.iloc[-1]*new.iloc[1:]/new.iloc[0]])
  model=dated(st/f'coppie_{m}{fee}.csv')
  test=h[h.bps==fee].sort_values('date')
  assert len(model)==78 and model.market.eq(m).all() and model.bps.eq(fee).all()
  assert (model.date.to_numpy()==test.date.to_numpy()).all()
  np.testing.assert_array_equal(model[['a','b']].fillna('').values,test[['old','other']].fillna('').values)
  for r in model.itertuples():
   plans.append([m,fee,r.date,r.a,r.b,'U44_W08'])
  for d in new.groupby(new.index.to_period('M')).head(1).index:
   if m=='USA':
    a,b=top(d)[1][:2]
    if d>J:
     r=follow.loc[follow.index<d].iloc[-1]
     assert (d-r.name).days<=4 and [a,b]==[r.ticker1,r.ticker2]
    change=acts[(acts.cost==fee)&(acts.date==d)]
    if not change.empty:
     assert len(change)==1 and b==change.original.iloc[0]
     b=change.ticker.iloc[0]
    source='U44_USA'
   elif m=='EU':
    a,b=post.loc[d,['first','second']];source='U56'
   else:
    names=post.at[d,'targets_u44'].split('|')
    a,b=names if len(names)==2 else (np.nan,np.nan);source='U59'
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
assert not diff.any().any()
