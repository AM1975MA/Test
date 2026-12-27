from pathlib import Path
import numpy as np,pandas as pd,sys,os,json,re,hashlib
R=Path.cwd();B=R/'W18';P=B/'privato'
raw=R/'D2/inputs/Perseo_F29/frozen/corrette'
a=pd.DataFrame([json.loads(l) for l in open(P/'linee.jsonl')],columns='area id descrizione famiglia ticker quotazione n sha256'.split())
old=pd.read_csv(R/'W17/privato/universo.csv',keep_default_na=False)
assert not set(a.ticker.dropna())&set(old.symbol)
assert not set(a.id)&set(old['isin'])
a['stato']='nessuna linea idonea'
a['ammesso']=False
a['controllo']=''
measures=[]
for m in ['TR','EU','USA']:
 u=old.query('market==@m')
 with np.load(raw/(m+'.npz')) as ref:
  days=pd.DatetimeIndex(ref['dates']);days=days[(days>='2019-02-01')&(days<='2026-11-02')]
  bm=np.load(R/f'rebuild/senza/grid_{m}d2.npz')['bm'].item()
  bi=list(ref['names']).index(bm)
  bx=ref['close'][pd.DatetimeIndex(ref['dates']).get_indexer(days),bi]
 grp=a[(a.area==m)&a.ticker.notna()].sort_values(['ticker','id']);seen=set()
 out=[];labels=[]
 for i,r in grp.iterrows():
  b=(P/'raw'/(r.ticker+'.json')).read_bytes()
  assert hashlib.sha256(b).hexdigest()==r.sha256
  d=json.loads(b)['chart']['result'][0];meta=d['meta']
  assert meta['instrumentType']=='ETF' and meta['symbol']==r.ticker and meta['currency']==('USD' if m=='USA' else 'EUR')
  if r.ticker in seen or r.id in seen:
   a.loc[i,'stato']='duplicato';continue
  if re.search(r'(?i)\b(ETN|ETC|2x|3x|inverse|leveraged|daily short|short daily|[+-]1x|ultrashort)\b',str(r.quotazione)) or (m=='TR' and r.id[:2] in ('GB','JE','XS')):
   a.loc[i,'stato']='esclusione tipo';continue
  if r.ticker.endswith(('.F','.BE')) and m=='TR':
   a.loc[i,'controllo']='sede regionale'
  idx=pd.to_datetime(d['timestamp'],unit='s',utc=True).tz_convert(meta['exchangeTimezoneName']).tz_localize(None).normalize()
  x=pd.DataFrame(d['indicators']['quote'][0],index=idx);x['adj']=d['indicators']['adjclose'][0]['adjclose']
  x=x[~idx.duplicated(keep=False)].reindex(days).astype(float)
  x['div']=0.;x['split']=1.
  for k,events in d.get('events',{}).items():
   for e in events.values():
    day=pd.Timestamp(e['date'],unit='s',tz='UTC').tz_convert(meta['exchangeTimezoneName']).tz_localize(None).normalize()
    t=days.searchsorted(day)
    if t>=len(days) or day<days[0]:continue
    if k=='splits':x.iloc[t,x.columns.get_loc('split')]*=e['numerator']/e['denominator']
    elif k in ['dividends','capitalGains']:x.iloc[t,x.columns.get_loc('div')]+=e['amount']
  ok=(x[['open','close','low','high','volume','adj']]>0).all(axis=1)&(x.low<=x[['close','open']].min(axis=1)+1e-6)&(x.high>=x[['close','open']].max(axis=1)-1e-6)
  x.loc[~ok,['open','low','close','high','volume','adj']]=np.nan
  z=x.adj/x.close
  ret=x.adj.pct_change(fill_method=None)
  # Controllo anomalie, senza escludere un ETF per movimenti futuri
  a.loc[i,['valide','inizio','fine','salti25','split','distribuzioni','anomalie_div']]=[ok.sum(),str(x[ok].index.min())[:10],str(x[ok].index.max())[:10],(abs(ret)>.25).sum(),(x.split!=1).sum(),(x['div']>0).sum(),(abs(ret-((x.close+x['div'])/x.close.shift()-1))>.0075).sum()]
  if not ok.any():a.loc[i,'stato']='nessuna barra';continue
  seen.update([r.id,r.ticker]);a.loc[i,['ammesso','stato']]=[True,'in pannello']
  out.append(np.column_stack([x.open*z,x.adj,x.low*z,x.volume,x.open,x.close,x.low,x['div'],x.split]))
  labels.append(r.ticker)
 metrics=np.stack(out,axis=1)
 np.savez_compressed(P/(m+'_mercato.npz'),daily=metrics,names=labels,dates=days.values,bm=bx)
 print(m,metrics.shape,flush=True)
 g=a[a.area==m];measures.append([m,len(g),g.ticker.notna().sum(),len(labels),int(g.valide.sum()),int(g.salti25.sum()),int(g.split.sum()),int(g.anomalie_div.sum())])
a.to_csv(P/'anagrafica.csv',index=False)
pd.DataFrame(measures,columns='area richiesti scaricati pannello sedute_valide salti25 split scarti_distribuzioni'.split()).to_csv(B/'copertura.csv',index=False)
