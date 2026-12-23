from fattori import *
import warnings,zipfile
from scipy.special import softmax
exec(src('et12/code/stima08.py','PRE=[','def features'))
exec(src('et12/code/stima08.py','def fit(','def build('))
exec(src('et182/prices.py','def trail(','def brake('))
def mercato(m):
 a=arrays(m);d=pd.DatetimeIndex(a['dates']);ix=d.get_loc('2020-01-02');end=d.get_loc('2026-11-02')+1
 names=a['names'];days=d[ix:end]
 bm={'TR':'IE00B5BMR087','USA':'SPY','EU':'EXSA.DE'}[m]
 op,cl,lo=[pd.DataFrame(a[k][:end],index=d[:end],columns=names) for k in ['open','close','low']]
 prev=cl.ffill().shift();gap=op/prev-1
 u=arrays('USA');us=pd.Series(u['close'][:,list(u['names']).index('SPY')],index=pd.DatetimeIndex(u['dates']))
 mac=pd.DataFrame({'market':us/us.rolling(200,min_periods=150).mean()-1,'vol':us.pct_change(fill_method=None).rolling(20,min_periods=15).std()*np.sqrt(252)})
 mac=mac.reindex(days-pd.Timedelta(days=1),method='ffill').set_axis(days)
 def above(v):return (cl>v).where(cl.notna()&v.notna()).mean(1).shift().loc[days]
 severe=(mac.market<-.08)&(above(cl.shift(21))<.32)&(above(cl.rolling(63,min_periods=40).mean())<.32)&(mac.vol>.24)
 g=np.where(severe,.66,1.)
 ref=np.load('et12/dati/D2/'+m+'.npz')
 print(m,'scarti tetto',sum(g!=ref['g']),flush=True)
 def pad(x,v):return np.ascontiguousarray(np.column_stack([x.iloc[ix:].values,np.full((len(days),2),v)]))
 q=dict(dates=days.values,tickers=np.r_[names,np.array(['CASH_A','CASH_B'])],bm=np.array(bm),g=g,events=np.zeros(len(days),bool),
  O=pad(op.fillna(prev).fillna(1.),1.),C=pad(cl.ffill().fillna(1.),1.),PC=pad(prev.fillna(1.),1.),L=pad(lo.fillna(prev).fillna(1.),1.),
  observed=pad(op.notna(),True),low_observed=pad(lo.notna(),True),gap=pad(gap.fillna(0.),0.),risk_mode=np.zeros(len(days),'u1'))
 for k,th in [('ud1',-.01),('uneg',0)]:q[k]=(gap<th).where(gap.notna()).mean(1).fillna(0).loc[days].values.astype(float)
 b=cl.loc[days,bm].where(lo.loc[days,bm].notna())
 good=((b>b.ewm(span=21,min_periods=21,adjust=False).mean())&(b>b.shift(5))).shift(fill_value=False)
 q['recovery']=good.rolling(2).sum().eq(2).values;q['cooldown_rule']=np.where(q['recovery'],2,0).astype('u1')
 trail(q)
 # Freno ET08. Costruzione anche nel 2019, con ritardo di 5 aperture.
 begin=max(0,d.get_loc('2020-01-02')-229);cl=cl.iloc[begin:];log=np.log(cl);j=cl.columns.get_loc(bm)
 def lag(x):return x.shift().to_numpy()
 def slope(n):
  t=np.arange(n,dtype=float);t-=t.mean()
  return lag(sum(x*log.shift(n-1-i) for i,x in enumerate(t))/(t@t))
 sigma=lag(log.diff().rolling(63,min_periods=50).std());s=np.where(sigma>0,sigma,np.nan)
 alert=((cl[bm]/cl[bm].rolling(63,min_periods=50).max()<=.92)|(cl[bm]/cl[bm].shift(5)<=.95)).shift(fill_value=False).values[:,None]
 b5=slope(5);draw=lag(log-log.rolling(63,min_periods=50).max())
 X=np.stack(np.broadcast_arrays(np.log(s),alert,b5/s,(b5-slope(21))/s,draw/s,lag(log.diff().rolling(10,min_periods=8).std())/s,lag(log.iloc[:,j:j+1].diff(5)),draw[:,j:j+1]),axis=-1)
 o=op.iloc[begin:].values;p=prev.iloc[begin:].values;low=np.fmin(lo.iloc[begin:].values,o)
 k,t=np.where((low<=.945*p)&np.isfinite(o)&np.isfinite(s)&(np.arange(len(o))[:,None]+5<len(o)))
 r=o[k+5,t]/np.minimum(o[k,t],.945*p[k,t])-1
 panel=pd.DataFrame(X[k,t],columns=PRE);panel['y']=np.select([r<=-s[k,t],r>=s[k,t]],[0,2],default=1)
 panel['date']=cl.index[k];panel['fine']=cl.index[k+5];panel['area']=m;panel['id']=t
 panel[np.isfinite(r)].to_csv(T/f'eventi{m}.csv',index=False)
 np.savez(T/f'pre{m}.npz',X=X[-len(days):],sigma=s[-len(days):],alert=alert[-len(days):])
 np.savez(T/f'prices_{m}.npz',**q)
def barre():
 q=np.load(T/'prices_TR.npz');days=pd.DatetimeIndex(q['dates']);hist=pd.DatetimeIndex(arrays('TR')['dates']);h=hist[:hist.get_loc(days[-1])+1]
 p=pd.read_csv(F/'project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[q['tickers'][:-2]]
 cols=['open','low','high','close','volume','dividend','split_ratio','observed']
 raw=np.full((len(h),len(p),8),np.nan);missing=[]
 with zipfile.ZipFile(next(Path('archive').glob('OLC108*.zip'))) as arc:
  for i,t in enumerate(p.symbol):
   path='OLC108/data/prices/'+t+'.csv.gz'
   if path not in arc.NameToInfo:missing.append(i);continue
   b=pd.read_csv(arc.open(path),compression='gzip',parse_dates=['date'],index_col='date')
   raw[:,i]=b.reindex(h)[cols].to_numpy(float)
 op,low,high,cl,vol,div,split,obs=np.moveaxis(raw,2,0)
 valid=(obs==1)&(vol>0)&(low>0)&(high>=low)&(cl>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
 pc=pd.DataFrame(np.where(valid,cl,np.nan)).ffill().shift().to_numpy()[-len(days):]
 med=pd.DataFrame(np.where(valid,vol,0)).rolling(20).median().shift().fillna(0).to_numpy()[-len(days):]
 np.savez(T/'barre.npz',raw=raw[-len(days):],pc=pc,med=med,missing=missing)
 print('barre',raw.shape,missing)
if __name__=='__main__':
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 for m in M:mercato(m)
 barre()
