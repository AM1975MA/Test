from pathlib import Path
import numpy as np,pandas as pd
R=Path('W02');L=R/'lean/out';s=pd.read_csv(R/'scambi.csv');rows=[]
for path in sorted(L.glob('*.csv')):
 tag=path.stem.split('_')[-1];ua=tag.startswith('UA')
 p=(Path('dataUA')/tag[2:]/'et206') if ua else Path('dati02')/tag
 nav=pd.read_csv(path);ref=pd.read_csv(p/'py.csv')
 off=len(ref)-len(nav)
 assert off in [0,573] and (ref.nav[:off]==10000).all()
 ref=ref.iloc[off:].reset_index(drop=True)
 assert (nav.date==ref.date).all()
 diff=max(abs(ref.nav-nav.nav))
 if ua:
  f=pd.read_csv(p/'py.fills');f.day-=off
 else:
  m=next(m for m in ['TR','USA','EU'] if tag.startswith(m));k=tag[len(m):]
  f=s.query('area==@m and variante==@k and scenario=="base"').rename(columns={'giorno':'day','prezzo':'price','quantita':'quantity','commissione':'fee'})
 g=pd.read_csv(path.with_suffix('.fills'))
 e=[]
 for col in ['day','id','price','quantity','fee']+(['stop'] if ua else []):
  e.append(np.max(abs(f[col].values-g[col].values)))
 assert e[0]==e[1]==0 and max(e)<1e-6 and diff<1e-6,(tag,e,diff)
 rows.append([tag,nav.date.iloc[0],len(nav),len(g),diff,*e[:5]])
pd.DataFrame(rows,columns='caso dal giorni ordini delta_nav delta_giorno delta_id delta_prezzo delta_quote delta_costo'.split()).to_csv(R/'lean.csv',index=False)
assert len(rows)==17;print(len(rows),sum(r[3] for r in rows),max(r[4] for r in rows))
# Indici, date dei punteggi, posizione del portafoglio U44 prima e dopo l'esecuzione
aud=[];reg=[]
for m in ['TR','USA','EU']:
 prefix='' if m=='TR' else m
 a=pd.concat([pd.read_csv(x) for x in sorted(Path('workhist').glob(prefix+'CANDIDATI_20*.csv.gz'))],ignore_index=True)
 a=a.query("date<'2026-11-02'")
 assert not a.duplicated(['date','ticker']).any()
 for d,b in a.groupby('date'):
  r=b.score.where(b.eligible).rank(ascending=False,method='max')
  err=((r.fillna(0)!=b['rank'].fillna(0))).sum()
  z=[b[col].dropna().max() for col in ['known','score_date','us_score_date']]
  assert all(t<d for t in z)
  reg.append([m,d,*z,len(b),r.notna().sum(),err,int((r.fillna(0)!=b['rank'].fillna(0))[b['rank']<=10].sum())])
 print(m,len(a),a.date.nunique())
 base=Path('orig/Perseo_F29/frozen/project/u87_esecuzione')
 t=pd.read_csv(base/'NASTRO_STORIA.csv.gz').query('market==@m and date<"2026-07-01"').copy()
 o=pd.read_csv('workhist/ORDINI_U44_STORIA.csv.gz').query('market==@m and date<"2026-07-01"')
 o=o.merge(t[['date','ticker','mark','stop_fill']],on=['date','ticker'],how='left',validate='m:1')
 o['q']=o.signed_notional_eur/np.where(o.kind=='STOP',o.stop_fill,o.mark);assert o.q.notna().all()
 t=t.merge(o.groupby(['date','ticker']).q.sum().reset_index(),on=['date','ticker'],how='left')
 err=abs(t.post_units-t.pre_units-t.q.fillna(0))
 print('U44',len(o),err.max(),sum(err>1e-6))
 aud.append([m,len(t),len(o),t.date.max(),sum(err>1e-6),err.max()])
pd.DataFrame(reg,columns='area piano noto score_locale score_USA righe classificati difformi difformi10'.split()).to_csv(R/'graduatorie.csv',index=False)
pd.DataFrame(aud,columns='area posizioni ordini fine errori max_scarto_quote'.split()).to_csv(R/'u44.csv',index=False)
x=pd.read_csv('workhist/SEGNALI.csv').query("date<'2026-11-02'")
for c in ['known','latest_training_end','local_known']:
 assert (x.loc[x[c].notna(),c]<x.loc[x[c].notna(),'date']).all()
print('U75',len(x),x.latest_training_end.notna().sum())
