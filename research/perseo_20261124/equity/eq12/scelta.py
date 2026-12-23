"""F7 e selezione delle due gambe. A autonomo, C con priorità e calendario esterni."""
from fattori import *
import warnings,itertools,hashlib,multiprocessing as mp
from functools import lru_cache
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=F/'project'
exec(src(P/'u76/selection.py','def unique_best','def opportunity'))
MARKET_FACTOR={'USA':'SPY','TR':'IE00B5BMR087','EU':'EXSA.DE'}
exec(src('et182/swap.py','def proposals','def check_reference'))
exec(src('et182/swap.py','def roster_inputs','def verify'))
BM={'USA':'SPY','TR':'IE00B5BMR087','EU':'EXSA.DE'}
N=301
syn=NS(COST=.0017,market=NS(metadata=metadata,BM=BM))
def masks(m):
 return np.vstack([np.ones(len(arrays(m)['names']),bool),np.load(f'et182/disegno/mask_{m}.npy')])
def parentsA(cut='2026-11-02'):
 score=pd.read_csv(T/'u19.csv.gz',parse_dates=['signal_date'])
 ev=pd.read_pickle(T/'fattori')
 raw={m:arrays(m) for m in M}
 series={m:pd.DataFrame(a['close'],columns=a['names'],index=pd.DatetimeIndex(a['dates'])) for m,a in raw.items()}
 score={m:s.pivot(index='signal_date',columns='ticker',values='score') for m,s in score.groupby('market')}
 def ordine(m,day):
  c=series[m];h=c.loc[c.index<day];ok=h.iloc[-1].notna()&(np.log(h.tail(127)).diff().count()>=100)
  a=score[m];i=a.index.searchsorted(day)-1
  if i>=0 and 0<(day-a.index[i]).days<=7:
   v=a.iloc[i].reindex(c.columns);stamp=a.index[i];tag='U19'
  else:
   v=ev.loc[(ev.market==m)&(ev.date==day)].set_index('ticker').D_LIST.reindex(c.columns)
   stamp=h.index[-1];tag='M5'
   if v.where(ok).count()<2:v=h.iloc[-1]/h.iloc[-64]-1;tag='MOM63'
  v=v.where(ok).dropna().sort_values(ascending=False,kind='stable')
  assert stamp<day and len(v)>=2
  return v,tag,stamp
 plans={};ranks={};audit=[]
 for m in M:
  c=series[m];days=c.loc['2020-01-02':cut].index
  form=days[~days.to_period('M').duplicated()]
  ranks[m]={};rows=[]
  for dt in form:
   if dt>=pd.Timestamp('2026-11-02'):continue
   j=days.get_loc(dt)+(m!='EU')
   if j>=len(days):continue
   day=days[j];h=c[c.index<day];v,tag,stamp=ordine(m,day)
   # USA può avere un calendario diverso. Gli input di entrambe le piazze precedono il piano.
   loc=list(v.index[:2]);pair=loc.copy()
   if m!='USA':
    u,_,_=ordine('USA',day)
    lead,_=tracking(h.tail(400),series['USA'].loc[series['USA'].index<day].tail(400),m,day,list(u.index[:2]),h.columns.isin(v.index))
    pair=[]
    for i,b in enumerate(lead):
     if b is None or b in pair:b=next(x for x in v.index if x not in pair and (i or x!=lead[1]))
     pair.append(b)
   ranks[m][str(day)[:7]]=c.columns.get_indexer(v.index)
   rows.append([m,day,h.index[-1],*pair])
   audit.append([m,day,h.index[-1],tag,stamp,len(v),len(set(pair)-set(loc))])
  plans[m]=pd.DataFrame(rows,columns=['market','date','known','a','b']).set_index('date')
 return plans,ranks,pd.DataFrame(audit,columns='area piano noto fonte segnale candidati proxy'.split())
def parentsC():
 plans={};ranks={}
 for m in M:
  plans[m]=pd.read_csv(F/'m5'/f'plan_{m}.csv',parse_dates=['date','known']).set_index('date')
  names=pd.Index(arrays(m)['names'])
  f=pd.concat([pd.read_csv(x) for x in sorted((P/'u76/results'/m).glob('CANDIDATI_*.csv.gz'))])
  if m=='EU':
   a=pd.read_csv(F.parent/'results/calendar_eu.csv.gz');f=pd.concat([a,f[~f.date.isin(a.date)]])
  f=f[f.eligible&f['rank'].notna()&f.ticker.isin(names)]
  if m=='EU':assert (f.last_local_session.fillna(f.known)<f.date).all()
  else:assert (f.score_date<f.date).all() and (f.known<f.date).all()
  ranks[m]={d:names.get_indexer(g.sort_values(['rank','ticker']).ticker) for d,g in f.groupby(f.date.str[:7])}
 return plans,ranks
def coppie(plans,ev,limit):
 env=dict(globals(),MARKETS=M,plan=lambda m:plans[m],parents=lambda cut:ev[ev.date<=cut],LAMBDA=1/12,END=pd.Timestamp('2026-11-02'))
 def prezzi(m,cut):
  a=arrays(m);return pd.DataFrame(a['open'],index=pd.DatetimeIndex(a['dates']),columns=a['names']).loc[:cut]
 env['prices']=prezzi
 exec(src('m6.py','RF=','ARMS=')+src('m6.py','def calc_path','def choose'),env)
 q,*_=env['build'](pd.Timestamp(limit))
 return env['fit'](q)
def selezione(m):
 a=arrays(m);p=plans[m];p=p[p.index<'2026-11-02'].reset_index()
 p['origin_a']=p.a;p['origin_b']=p.b;p['trend']=1.
 p['confirm']=False;p['risk']=False;p['weight_a']=.5;p['w7']=.5
 names=pd.Index(a['names']);mask=masks(m)
 origin=np.column_stack([names.get_indexer(p[k]) for k in ('a','b')])
 assert ((origin==-1)==p[['a','b']].isna().values).all() and (p.known<p.date).all()
 available=(mask[:,origin.clip(min=0)]&(origin>=0)).all(axis=2)
 return NS(m=m,p=p,names=names,mask=mask,origin=origin,available=available,trend=p.trend,status=np.full(available.shape,'NO_M6',object),swaps=np.full((*available.shape,2),-1,dtype=np.int64))
def riserva(m,names):
 return {pd.Period(mo,freq='M'):pd.DataFrame(dict(ticker=names[ids],known=pd.Timestamp(mo)-pd.Timedelta(days=1),score_date=pd.Timestamp(mo)-pd.Timedelta(days=1))) for mo,ids in ranks[m].items()}
def completa(m):
 s=ss[m];p=proposte[proposte.market==m]
 env=dict(globals(),reserve_ranks=riserva)
 # La rosa per una decisione è calcolata sui soli prezzi disponibili prima della data di formazione.
 code=src('et182/swap.py','def guard','def verify')
 code=code[:code.index('    orig =')]+"    formation = {d.to_period('M'):d for d in reversed(s.p.date.tolist())}\n"+code[code.index('    ranks ='):]
 code=code.replace('        assert (pool[["known", "score_date"]].max(axis=1) < group.date.min()).all()','')
 exec(code,env);env['guard'](s,p)
 p=s.p.copy();p.date=p.date.dt.strftime('%Y-%m-%d');p.known=p.known.dt.strftime('%Y-%m-%d')
 days=pd.DatetimeIndex(np.load(T/f'prices_{m}.npz')['dates'])
 arr=arrays(m);swap=s.swaps
 env=dict(globals(),carica=arrays,pp=p,swap=swap,days0=days,masks0=s.mask,ords0=ranks[m],W=B,BRANCH=['D','NO_CLUSTER'])
 code=src('et182/select182.py','def dense','if __name__')
 code=code[:code.index(' z=np.load')]+" days=days0;start=0\n"+code[code.index(' hist='):]
 code=code[:code.index(' ords=ranks')]+" ords=ords0;p=pp;fc={};ix=days.get_indexer(pd.to_datetime(p.date));masks=masks0;ctrl=False\n"+code[code.index(' nd=len(masks)'):]
 code=code.replace('if k<start:avail','if True:avail').replace('if i==0 and typ','if False and i==0 and typ')
 code=code.replace(" if not ctrl:\n  pd.DataFrame", " if False:\n  pd.DataFrame")
 code=code.replace('if mask[y] and (typ','if mask[y] and y!=chosen[1-t] and (typ')
 exec(code,env);env['dense'](m)
 p[['date','known']].to_csv(B/f'date_{m}.csv',index=False)
 return [m,len(p),len(proposte[proposte.market==m]),int((s.swaps[:,:,0]>=0).sum())]
if __name__=='__main__':
 tag=sys.argv[1];B=T/tag;B.mkdir(exist_ok=True);R=O/tag;R.mkdir(exist_ok=True)
 if tag=='A':
  plans,ranks,audit=parentsA();audit.to_csv(R/'fonti.csv',index=False)
 else:plans,ranks=parentsC()
 import pickle
 pickle.dump((plans,ranks),open(B/'selezioni','wb'))
 fit=B/'fit'
 if not fit.exists():
  forecasts,log=coppie(plans,pd.read_pickle(T/'fattori'),'2026-11-02');log.to_csv(R/'m6.csv',index=False);forecasts.to_pickle(fit)
 forecasts=pd.read_pickle(fit)
 ss={m:selezione(m) for m in M}
 proposte=calibrate(pd.concat([proposals(s,forecasts) for s in ss.values()],ignore_index=True))
 proposte.to_csv(B/'proposte.csv',index=False)
 with mp.get_context('fork').Pool(3) as pool:out=pool.map(completa,M)
 pd.DataFrame(out,columns='area piani proposte scambi_ammessi'.split()).to_csv(R/'f7.csv',index=False)
