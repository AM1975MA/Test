from pathlib import Path
import pandas as pd,numpy as np,sys,json
src=Path('W18/scarica.py').read_text()
exec(src[:src.index('groups=[')])
D=P/'verifica';D.mkdir(exist_ok=True)
sys.path.insert(0,'W10');import conto
m='TR';q=conto.carica(m);d=pd.DatetimeIndex(q['dates'])
names=old[old.market==m].reset_index(drop=True)
z=np.load('W17/privato/FULL/TR_conti.npz');orders=z['G_ord']
g=conto.griglia(m,True)
syms=names.loc[np.unique(orders['id']),'symbol'].to_dict()
with cf.ThreadPoolExecutor(2) as pool: docs=list(pool.map(fetch,syms.values()))
recs=[];aud=[];repl=[b.copy() for b in g]
for (j,sym),b in zip(syms.items(),docs):
 if not b:continue
 a=b['chart']['result'][0];mt=a['meta']
 assert mt['symbol']==sym and mt['currency']=='EUR'
 idx=pd.to_datetime(a['timestamp'],unit='s',utc=True).tz_convert(mt['exchangeTimezoneName']).tz_localize(None).normalize()
 x=pd.DataFrame(a['indicators']['quote'][0],index=idx);x=x[~idx.duplicated(keep=False)].reindex(d)
 ts=orders[orders['id']==j];ev=a.get('events',{});n=0
 for r in ts:
  h=r['day'];y=x.iloc[h]
  diff=y.open/g[0][h,j]-1
  lo=y.low/g[1][h,j]-1
  recs.append([sym,d[h],r['stop'],y.open,g[0][h,j],diff,y.low,g[1][h,j],lo,y.volume,abs(r['qty'])])
  n+=int(np.isfinite(diff) and abs(diff)<1.e-6)
 ok=(x.volume>0)&(x.low>0)&(x.open>=x.low)&(x.open<=x.high)&(x.close>=x.low)&(x.close<=x.high)
 for k,f in [(0,'open'),(1,'low')]:
  repl[k][:,j]=np.where(ok&g[3][:,j],x[f],g[k][:,j])
 aud.append([sym,len(ts),n,len(ev.get('splits',{})),hashlib.sha256((D/(sym+'.json')).read_bytes()).hexdigest()])
pd.DataFrame(aud,columns='ticker ordini coincidono split sha'.split()).to_csv(D/'serie.csv',index=False)
df=pd.DataFrame(recs,columns='ticker data stop open_nuova open_orig delta low_nuovo low_orig delta_min volume quantita'.split())
df.to_csv(D/'riscontro.csv',index=False)
print('ETF, movimenti, aperti comuni, coincidenti, minimi comuni, coincidenti, volume sotto quantità',len(aud),len(orders),df.delta.count(),(df.delta.abs()<1e-6).sum(),df.delta_min.count(),(df.delta_min.abs()<1e-6).sum(),(df.volume<df.quantita).sum())
print(df.loc[(df.delta.abs()>1e-6)|df.delta.isna()|(df.delta_min.abs()>1e-6)|(df.volume<df.quantita)].head(13).to_string(index=False))
gids,w,mode,br,cap,shock=[z['G_'+k] for k in 'ids weights mode brake cap shock'.split()]
conto.griglia=lambda *args:repl
st=d.searchsorted('2024-01-01');en=len(d)-1
v,o,_=conto.simula(m,gids,w,mode,np.where(br[:,None],q['dist'],.055),cap,st,en,shock=shock,intere=1,slip=10)
print('sostituendo aperture e minimi validi disponibili, restanti grandezze originali',len(o),v[-1],100*((v[-1]/1e4)**(365.2425/(d[en]-d[st]).days)-1))
