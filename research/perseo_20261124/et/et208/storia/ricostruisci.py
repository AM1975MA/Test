"""Ricostruzione indipendente TR prima di F7. U109 mai usato per scegliere le coppie."""
from donatore import *
sys.path[:0]=[str(P/x) for x in ('u46','u91','u92','u67')]
from universe import cluster_sample
from bars import metadata
from omologhi import HOMOLOGUES
from veto import scegli_coppia
def ranks(cal,until):
 cols=['ticker','score','eligible','rank','date','known','score_date','us_score_date']
 r=pd.concat([pd.read_csv(x,usecols=cols,parse_dates=cols[4:]) for x in sorted(D.glob('CANDIDATI_20*.csv.gz'))],ignore_index=True)
 r=r[r.date.dt.to_period('M')<=until.to_period('M')].copy()
 r['formation']=r.date
 r.date=r.formation.dt.to_period('M').map(pd.Series(cal,index=cal.to_period('M')))
 r=r[r.date<=until].copy()
 assert r.date.notna().all() and (r.formation<=r.date).all() and (r.known<r.formation).all() and (r.score_date<r.formation).all()
 cs=pd.read_csv(D/'CANDIDATI_TR.csv.gz',parse_dates=['date'])[['date','ticker','family','cluster']]
 a=r.merge(cs,on=['date','ticker'],validate='one_to_one')
 assert len(r)==len(a)
 return {d:g.set_index('ticker') for d,g in a.groupby('date')}
def groups(h,vol,meta):
 lr=np.diff(np.log(h.values),axis=0);n=np.isfinite(lr).sum(0)
 ok=np.isfinite(h.values[-1])&(n>=100)
 x=np.flatnonzero(ok);names=h.columns
 val=np.nanmedian(vol[-63:,x]*h.values[-63:,x],axis=0)
 reps=pd.DataFrame(dict(j=x,t=names[x],obs=n[x],val=val,f=meta.loc[names[x],'family'].values))
 ids=reps.sort_values(['obs','val','t'],ascending=[False,False,True]).drop_duplicates('f').j
 union=np.unique(np.r_[ids,names.get_loc(BM)])
 sel,cl,_=cluster_sample(lr[:,union],np.ones(len(union),bool))
 return {meta.at[names[j],'family']:(names[j],c) for j,c in zip(union[sel],cl) if j in ids.values}
def region(z,h,meta):
 if not z.cluster.ge(0).any():
  z=z.copy();cand=z[z.eligible&z['rank'].notna()].sort_values('rank',kind='stable').drop_duplicates('family')
  names=cand.index[cand.index.isin(h.columns)]
  t=h[names];ix,cs,_=cluster_sample(np.log(t).diff().values[-126:],t.tail(3).notna().any().values)
  z.loc[names[ix],'cluster']=cs
 v=z.loc[z.index.isin(meta.index)&z.eligible&z['rank'].notna()&z.score.notna()&z.cluster.ge(0)].sort_values('rank').drop_duplicates('family')
 pos,why=scegli_coppia(np.arange(len(v)),v.score.values,v.cluster.values)
 return list(v.index[list(pos)])
def select(src,reg,groups,meta):
 selected=[];cs=set();fs=set()
 def push(t,how):
  if t not in meta.index or len(selected)==2:return False
  fam=meta.at[t,'family']
  if fam not in groups or fam in fs:return False
  name,c=groups[fam]
  if c in cs:return False
  fs.add(fam);cs.add(c);selected.append((name,how));return True
 for t in src:push(t,'diretto')
 for t in src:
  if t not in meta.index:
   for alt in HOMOLOGUES['TR'].get(t,[]):
    if push(alt,'omologo'):break
 for t in reg:push(t,'U91')
 return selected
def run(t,orders,cal,until,alter=False,serialized=1):
 bars=np.load(F/'corrette/TR.npz');days=pd.DatetimeIndex(bars['dates']);names=pd.Index(bars['names']);meta=metadata('TR')
 cl=bars['close'];vol=bars['volume']
 if alter:
  cl[days>until]=1e8;vol[days>until]=999999
 elif until<days[-1]:
  k=days.searchsorted(until,side='right');cl=cl[:k];vol=vol[:k];days=days[:k]
 closes=pd.DataFrame(cl,columns=names,index=days)
 dct=ranks(cal.index,until);observed=pd.DataFrame(t[2],index=t[0].index,columns=t[1])
 if serialized:
  from io import StringIO
  if serialized==1:orders=pd.read_csv(StringIO(orders.to_csv(index=False,float_format='%.14g')),parse_dates=['date'])
  x=pd.read_csv(P/'u87_esecuzione/NASTRO_STORIA.csv.gz',parse_dates=['date']).query("market=='TR' and date<'2026-07-01'")
  y=pd.read_csv(P/'u87_esecuzione/NASTRO_CODA_TR.csv.gz',parse_dates=['date']).query("date>='2026-07-01'")
  observed=pd.concat([x,y]).pivot(index='date',columns='ticker',values='mark')
 observed=observed.loc[:until]
 units=orders.assign(q=orders.signed_notional/orders.price).pivot_table(index='date',columns='ticker',values='q',aggfunc='sum').reindex(observed.index,fill_value=0.).fillna(0.).cumsum()
 flow={d:g for d,g in orders.groupby('date')};out=[];monthly=[];aud=[];reg=None;prev=[]
 for i,d in enumerate(days[:-1]):
  if d<pd.Timestamp('2020-01-02') or days[i+1]>until:continue
  buy=set()
  for o in flow[d].itertuples() if d in flow else []:
   if o.signed_notional>0:buy.add(o.ticker)
  assert units.loc[d].min()>-1e-7
  if d not in dct and not buy:continue
  book=units.loc[d].copy()
  values=book[book>1e-7]*observed.loc[d,book.index[book>1e-7]]
  assert values.notna().all()
  held=values.sort_values(ascending=False,kind='stable').index.tolist();src=[a for a in held if a!=BM or len(held)<=2]
  trade=days[i+1];isM=d in dct
  if isM:
   f=d;z=dct[d];h=closes.iloc[i-127:i]
   reg=region(z,h,meta);g=groups(h,vol[i-127:i],meta)
   top=set(meta.loc[z[z.eligible & z['rank'].notna() & z.index.isin(meta.index)].sort_values('rank').index,'family'].drop_duplicates().head(10))
   latest=closes[BM].iloc[:i];last=latest[latest.index.to_period('M')<d.to_period('M')].groupby(lambda u:u.to_period('M')).tail(1).tail(10)
   trend=(len(last)==10 and last.notna().all())
   monthly.append(dict(date=d,reg='|'.join(reg),known=z.known.max(),score=z.score_date.max(),src='|'.join(src),has_trend=trend))
   seen=set(held)
  else:
   if f.to_period('M')!=d.to_period('M') or trade.to_period('M')!=d.to_period('M'):continue
   fresh=(set(src)&buy)-seen;seen.update(held)
   if not fresh:continue
  pick=select(src,reg,g,meta)
  if len(pick)<2:
   if not isM:continue
   pick=[(t,'U91') for t in reg]
  pair=[x[0] for x in pick]
  if not isM and set(pair)==set(prev):continue
  hist=np.log(closes[pair].iloc[i-63:i+1]).diff().dropna()
  confirmed=all(meta.at[x,'family'] in top for x in pair)
  veto=bool(trend and not confirmed and len(hist)>=45 and hist.iloc[:,0].corr(hist.iloc[:,1])>=.8)
  if not isM:aud.append(dict(known=d,date=trade,a=pair[0],b=pair[1],executed=not veto))
  if veto:
   if not isM:continue
   pair=reg;pick=[(t,'veto_U91') for t in reg]
  prev=pair
  out.append(dict(date=trade,known=d,formation=f,ranking=z.score_date.max(),roster=days[days.get_loc(f)-1],gap=abs(values[src[0]]-values[src[1]]) if len(src)>=2 else np.nan,kind='M' if isM else 'R',source='|'.join(src),region='|'.join(reg),a=pair[0],b=pair[1],via_a=pick[0][1],via_b=pick[1][1],confirmed=confirmed,veto=veto,match_source=len(set(pair)&set(src))))
 return pd.DataFrame(out),pd.DataFrame(monthly),pd.DataFrame(aud)
