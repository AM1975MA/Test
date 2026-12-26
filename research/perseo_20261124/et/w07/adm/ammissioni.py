"""Verifica di ammissioni U76 usando chiusure ricostruite e gruppi U87 usando U75 come genitore."""
from pannelli import *
sys.path.insert(0,str(P/'u46'))
from universe import cluster_sample
def audit(m):
 z=np.load(m+'.npz')
 h=pd.DataFrame(z['cl'],index=pd.DatetimeIndex(z['dates']),columns=z['names'])
 d=h.loc['2020':].index
 first=d[~d.to_period('M').duplicated()]
 last=h.index[h.index.searchsorted(first)-1]
 ref=pd.concat([pd.read_csv(x,parse_dates=['date','known','score_date','us_score_date']) for x in sorted(Path('../workhist').glob(('' if m=='TR' else m)+'CANDIDATI_20*.csv.gz'))],ignore_index=True)
 ref=ref[ref.date<'2026-11-02'].copy()
 global sign
 sign=ref.set_index(['date','ticker']).score
 assert first.equals(pd.DatetimeIndex(ref.date.unique())) and len(first)==82
 assert len(ref)==len(first)*h.shape[1] and set(ref.ticker)==set(h.columns)
 assert (ref[['score_date','us_score_date','known']].max(axis=1)<ref.date).all()
 ans=[];masks=[]
 for day,k in zip(first,last):
  f=ref[ref.date==day].set_index('ticker').loc[h.columns]
  assert f.known.eq(k).all()
  prefix=h.iloc[:h.index.searchsorted(day)]
  ok=prefix.iloc[-1].gt(0)
  assert ok.equals(h.iloc[h.index.get_loc(day)-1].gt(0))
  ranks=f.score.where(ok).rank(method='max',ascending=False)
  bad=ranks.fillna(0)!=f['rank'].fillna(0)
  ans.append([m,day,k,len(f),ok.sum(),f.eligible.sum(),(ok!=f.eligible).sum(),bad.sum(),(bad&(ranks.le(10)|f['rank'].le(10))).sum()])
  masks.append(pd.DataFrame(dict(date=day,known=k,ticker=h.columns,eligible=ok.values,rank=ranks.values)))
 masks=pd.concat(masks)
 masks.to_csv(m+'_elig.csv.gz',index=False)
 qa=pd.DataFrame(ans,columns='area formazione noto righe ammessi originali scarti_ammissioni scarti_rango scarti_top10'.split())
 print(qa.sum(numeric_only=True),qa.query('scarti_ammissioni>0').head(),flush=True)
 qa.to_csv(m+'_audit.csv',index=False)
 return h,masks
sys.path[:0]=[str(P/'u67'),str(P/'u92')]
from veto import scegli_coppia
from bars import metadata
def clusters(h,masks,m):
 cal=pd.read_csv('../old/W06/ingressi/U75.csv',parse_dates=['date','known']).query("market==@m and bps==15 and date<'2026-11-02'").set_index('date')
 assert (cal.known<cal.index).all()
 if m=='TR':
  fam=pd.read_csv(P/'u64/results/CATALOGO_TR.csv').set_index('isin').family.reindex(h.columns)
  ref=pd.read_csv('../workhist/CANDIDATI_TR.csv.gz',parse_dates=['date']).set_index(['date','ticker'])
 else:
  f=pd.read_csv(P/'u69/FAMIGLIE.csv').query("market==@m").set_index('ticker')
  f0=f.dropna(subset=['isin','family']).set_index('isin').family.to_dict()
  fam=f.family.fillna(f['isin'].map(f0)).fillna(f['isin']).reindex(h.columns)
 fam=fam.fillna(fam.index.to_series())
 reg=pd.read_csv(P/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query("market==@m").set_index('date')
 meta=metadata(m)
 groups=[];control=[];out=[]
 bymon={k:v for k,v in masks.groupby(masks.date.dt.to_period('M'))}
 file=Path('../workhist')
 for day,r in cal.iterrows():
  t=bymon[day.to_period('M')].set_index('ticker')
  t['family']=fam;t['priority']=2
  got=t.date.iloc[0];assert got<=day
  hist=h.iloc[:h.index.searchsorted(day)].tail(127)
  assert hist.index.max()<day
  u=t.loc[t.eligible&t['rank'].notna()].sort_values('rank',kind='stable')
  def group(reps):
   frame=hist[reps]
   idx,lab,_=cluster_sample(np.log(frame).diff().iloc[1:].to_numpy(),frame.tail(3).notna().any().to_numpy())
   labels=pd.Series(-1,index=t.index)
   labels.loc[reps[idx]]=lab
   return labels
  for how in (['data','mese'] if got!=day else ['data']):
   x=pd.Series(-1,index=t.index)
   if pd.notna(r.a) and pd.notna(r.b):
    t.loc[r.a,'priority']=0;t.loc[r.b,'priority']=1
    sel=t.loc[(t.eligible&t['rank'].notna()&((got==day)or(how=='mese')))|t.priority.lt(2)]
    x=group(sel.sort_values(['priority','rank'],kind='stable').drop_duplicates('family').index)
   if how=='data':
    groups.append(t[['family','rank']].assign(date=day,cluster=x).reset_index())
    if m=='TR':
     f=ref.loc[day].loc[t.index]
     y=f.cluster;common=(x>=0)&(y>=0)
     a=x[common].to_numpy();b=y[common].to_numpy()
     pairs=((a[:,None]==a)!=(b[:,None]==b)).sum()//2
     control.append([day,r.known,len(t),(x>=0).sum(),(y>=0).sum(),(t.family!=f.family).sum(),(x!=y).sum(),((x>=0)!=(y>=0)).sum(),pairs])
   mode='U87' if (x>=0).any() else 'U46_RICOSTRUITO'
   if mode!='U87':x=group(u.drop_duplicates('family').index)
   good=u.loc[u.index.isin(meta.index)&(x.loc[u.index].values>=0)].drop_duplicates('family')
   # In U67 solo il segno del punteggio serve, recuperato per ciascun anno prima di decidere.
   v=sign.loc[got].reindex(good.index)
   assert v.notna().all()
   ids,label=scegli_coppia(np.arange(len(good)),v.to_numpy(),x.loc[good.index].to_numpy())
   picks=good.index[list(ids)].tolist() if len(ids) else ['','']
   old=reg.loc[day,['a','b']].fillna('').tolist()
   out.append([m,day,got,how,mode,len(good),*picks,*old,label,reg.at[day,'esito'],int(picks!=old),int(mode!=reg.at[day,'origine_cluster'])])
 pd.concat(groups).to_csv(m+'_gruppi.csv.gz',index=False)
 if m=='TR':
  qa=pd.DataFrame(control,columns='data noto righe classificati originali famiglie_diverse diversi presenza_diversa coppie_diverse'.split())
  qa.to_csv('TR_gruppi_audit.csv',index=False)
  print(qa.sum(numeric_only=True),qa.query('diversi>0').head(),flush=True)
 zz=pd.DataFrame(out,columns='area data origine chiave modo disponibili a b base_a base_b esito esito_orig differente modo_diverso'.split())
 print(m,zz.groupby('chiave').differente.agg(['size','sum']),zz.query("differente==1 or chiave=='mese'").head().to_string(),flush=True)
 zz.to_csv(m+'_u91.csv',index=False)
if __name__=='__main__':
 for m in sys.argv[1:]:
  h,ms=audit(m)
  clusters(h,ms,m)
