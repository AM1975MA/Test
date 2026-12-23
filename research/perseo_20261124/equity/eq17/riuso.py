from inventario import *
x=pd.read_csv(T/'rettifiche.csv',parse_dates=['data']);p=x[x.area=='TR']
from prova.rettifiche import fonte
d2=fonte().query("market=='TR'").copy()
d2['data']=pd.to_datetime(d2.day);d2['codice']=d2.ticker
for n,k0 in zip('ohlc',['open','high','low','close']):d2[n]=d2[k0]/d2.fattore
d2['v']=d2.volume
checks=[]
for a in d2.itertuples():
 fn=T/'ft'/(a.symbol[:-3]+'_full.csv.gz')
 if fn.exists():
  row=pd.read_csv(fn,index_col=0).reindex([a.day]).iloc[0]
  checks.append([a.symbol,a.day,a.o,a.c,a.v,*row[['o','c','v']],abs(a.o-row.o)<=.0052 and abs(a.c-row.c)<=.0052 and a.v==row.v])
pd.DataFrame(checks,columns='symbol data o c v oFT cFT vFT conferma'.split()).to_csv(T/'D2_riscontri.csv',index=False)
d2.to_csv(T/'D2_conto.csv',index=False)
p=pd.concat([p,d2],ignore_index=True);assert not p.duplicated(['data','codice']).any()
z=np.load('tmp12/barre.npz');q=np.load('tmp15/prezzi.npz');d=pd.DatetimeIndex(q['dates']);names=pd.Index(q['tickers'][:-2])
raw=z['raw'];hist=pd.DatetimeIndex(np.load(T/'TR.npz')['dates'])
full=np.load(T/'olc.npy')[:hist.get_loc(d[-1])+1,:,[0,2,1,3,4,5,6,7]]
off=hist.get_loc(d[0]);assert np.array_equal(hist[off:off+len(d)],d)
ci=names.get_indexer(p.codice);ti=hist.get_indexer(p.data)
assert min(ci)>=0 and min(ti)>=0
assert np.array_equal(np.load(T/'TR.npz')['names'],names)
full[ti,ci,:5]=p[['o','l','h','c','v']].values;full[ti,ci,7]=1.
for v,value in [(5,0),(6,1)]:full[ti,ci,v]=np.nan_to_num(full[ti,ci,v],nan=value)
cross=pd.read_csv(T/'scambi.csv',parse_dates=['data'])
k=hist.get_indexer(cross.data);j=names.get_indexer(cross['isin'])
assert min(k)>=off and min(j)>=0
full[k,j,:5]=cross[['o','l','h','c','v']].values
full[k,j,7]=(cross.azione=='scambio').astype(int)
o,lo,hi,cl,vol,div,sp,obs=np.moveaxis(full,2,0)
valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
assert valid[ti,ci].all()
pc=pd.DataFrame(np.where(valid,cl,np.nan)).ffill().shift().to_numpy()[off:]
med=pd.DataFrame(np.where(valid,vol,0)).rolling(20).median().shift().fillna(0).to_numpy()[off:]
mask=np.zeros(raw.shape[:2],bool)
use=ti>=off
mask[ti[use]-off,ci[use]]=True;mask[k-off,j]=True
# Manteniamo il contenuto originale su ogni altra riga, anche sui simboli senza serie.
raw[mask]=full[off:][mask]
print('rettifiche conto',mask.sum(),raw.shape)
np.savez(T/'barre.npz',raw=raw,pc=pc,med=med,missing=z['missing'])
