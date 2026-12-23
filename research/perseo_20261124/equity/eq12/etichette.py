from mercati import *
import subprocess,ctypes as ct,multiprocessing as mp,copy
from functools import lru_cache
sys.path.insert(0,'et182')
from broker import Broker
TRAIN=[i for i in range(1,301) if (i-1)%100<70];TEST=[i for i in range(1,301) if i not in TRAIN]+[0]
@lru_cache(None)
def digit(t):return np.array(list(map(int,t)),np.int32)
def market(m):return z0
def choices(m,k):return data[k]
def collega():
 global ctrail
 ctrail=ct.CDLL(str(T/'trail.so')).targets
 ctrail.argtypes=[ct.c_int]*5+[ct.c_void_p]*10+[ct.c_int]*4+[ct.c_void_p]*2
 ctrail.restype=None
def ambiente(m,B,training=True):
 global z0,data
 q={k:np.ascontiguousarray(v) for k,v in np.load(T/f'prices_{m}.npz').items()}
 days=pd.DatetimeIndex(q['dates']);n=len(days);cash=len(q['tickers'])-2
 q['dist']=np.load(B/f'dist_{m}.npy');q['g7']=q['g']
 data={}
 for typ in ['D','NO_CLUSTER']:
  a=np.load(B/f'plans_{m}_{typ}.npz')
  ix=a['ix'];data[typ]=a['plan'],a['mode']
 q['events'][ix]=True
 test=data['D'][0][0,:,0]!=cash
 prev=days[ix]-pd.Timedelta(days=1)
 note=pd.read_csv(B/f'date_{m}.csv',parse_dates=['date','known'])
 assert (note.known<note.date).all() and (note.date==days[ix]).all()
 ix0=days.searchsorted(note.known,side='right')-1
 # Estensione dei soli regressori ai 64 giorni precedenti il primo ingresso.
 a=arrays(m);h=pd.DatetimeIndex(a['dates']).get_loc(days[0]);f={k:np.pad(a[key][h-70:h+n],[(0,0),(0,2)],constant_values=np.nan) for k,key in [('C','close'),('O','open'),('low','low')]}
 f.update(low_observed=np.isfinite(f['low']),observed=np.isfinite(f['O']))
 assert (ix0>=-1).all()
 z0=NS(m=m,days=days,q=q,book=Broker(q,str(q['bm'].item())),cash=cash,n=n,start=0,ix=ix,test=test,cut=ix0,
   stamp=days[ix].to_period('M').asi8,first=ix[test][0],end=np.r_[ix[1:],n-1],prev=[q[x].ctypes.data for x in ('C','low_observed','width','recover')],
   fixed=np.full((n,2),.055),nocap=np.ones(n),empty=np.zeros(len(ix),np.uint8),unit=np.ones(len(ix)),f=f)
 assert np.shares_memory(z0.book._buffers[5],q['risk_mode'])
 return z0
# Stesse funzioni di costruzione di ET182 con preistoria per i regressori e nessuna data fissa 2022.
part=src('et182/model.py','def path(','def train(')
part=part.replace('ii=z.ix[idx,None]-','ii=z.ix[idx,None]+70-').replace("q['low_observed'][rows,cols],q['C'][rows,cols]","z.f['low_observed'][rows,cols],z.f['C'][rows,cols]").replace("q['observed'][rows,cols],q['O'][rows,cols]","z.f['observed'][rows,cols],z.f['O'][rows,cols]").replace('rows=(z.cut[idx,None]-','rows=(z.cut[idx,None]+70-')
part=part.replace(" q['risk_mode'][:]=t.mode"," ids[:z.ix[0]]=z.cash;w[:z.ix[0]]=0.\n q['risk_mode'][:]=t.mode")
exec(part)
exec(src('et185/motore.py','def custom(','def evento('))
def esempio(r):
 z=z0;t=path(z.m,r,'NO_CLUSTER');ind=np.flatnonzero(z.test)
 x=np.full((len(ind),24),np.nan)
 for j,k in enumerate(ind):
  end=z.end[k]+1
  x[j,14:20]=[*t.ids[k],z.days[z.ix[k]].toordinal(),(z.days[z.cut[k]] if z.cut[k]>=0 else z.days[0]-pd.Timedelta(days=1)).toordinal(),z.days[end].toordinal() if end<z.n else 999999,t.info[k,0]]
 x[:,12:14]=[.5,0]
 if r in TRAIN:
  x[:,:12]=learn(t)
  ref=custom(t,.5)['nav'];weights=np.full(len(ind),.5)
  for j,k in enumerate(ind):
   end=z.end[k]+1
   if end>=z.n:continue
   for b,v in enumerate([2/3,1/3,.75,.25]):
    weights[j]=v;nav=custom(t,weights)['nav'];weights[j]=.5
    assert np.array_equal(nav[:z.ix[k]+1],ref[:z.ix[k]+1])
    x[j,20+b]=np.log(nav[end]/ref[end])
 else:
  x[:,:6]=features(t);x[:,9]=z.stamp[ind];x[:,11]=M.index(z.m)
 return x
def freno(B,R,limit='2026-11-02'):
 rows=[]
 for m in M:
  p=pd.read_csv(T/f'eventi{m}.csv',parse_dates=['date','fine'])
  q=np.load(T/f'prices_{m}.npz');days=pd.DatetimeIndex(q['dates'])
  a=np.load(B/f'plans_{m}_D.npz');ids=a['plan'][0,:,:2].astype(int).ravel()
  first=pd.Series(days[np.repeat(a['ix'],2)],index=ids).groupby(level=0).min()
  p['prima']=p.id.map(first)
  rows.append(p[(p.fine<=limit)&p.prima.notna()])
 panel=pd.concat(rows,ignore_index=True);log=[];coef={}
 for mo in pd.date_range('2020-01-01',limit,freq='MS'):
  t=panel[(panel.fine<mo)&(panel.prima<mo)]
  if t.date.nunique()<40 or t.y.nunique()!=3:continue
  w=1/t.groupby('date').date.transform('size').values
  pars=fit(t[PRE].values,t.y.values,w)
  assert t.fine.max()<mo and t.prima.max()<mo
  coef[mo.to_period('M')]=pars[:3]
  log.append([mo,len(t),t.date.nunique(),t.fine.max(),t.prima.max(),*pars[2].ravel()])
 frame=pd.DataFrame(log,columns='mese n date fine ultima_ammissione'.split()+['b'+str(i) for i in range(27)])
 if limit!='2026-11-02':return frame
 frame.to_csv(R/'freno.csv',index=False)
 for m in M:
  days=pd.DatetimeIndex(np.load(T/f'prices_{m}.npz')['dates'])
  a=dict(np.load(T/f'pre{m}.npz'));dist=np.full((len(days),a['X'].shape[1]+2),.055)
  for mo,par in coef.items():
   j=days.to_period('M')==mo
   v=predict(a['X'][j],*par);s=a['sigma'][j]
   wide=~a['alert'][j]&np.isfinite(s)&(v[...,0]-v[...,2]<.1)
   dist[j,:-2]=np.where(wide,np.clip(s*3,.055,.12),.055)
  np.save(B/f'dist_{m}.npy',dist)
if __name__=='__main__':
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 tag=sys.argv[1];B=T/tag;R=O/tag
 collega();freno(B,R)
 for m in M:
  if (B/f'etichette{m}.npy').exists():continue
  z=ambiente(m,B)
  with mp.get_context('fork').Pool(5) as pool:a=np.stack(pool.map(esempio,TRAIN+TEST,chunksize=4))
  np.save(B/f'etichette{m}.npy',a);print(m,a.shape,flush=True)
