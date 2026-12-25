import numpy as np,pandas as pd,sys,ctypes as ct
from pathlib import Path
sys.path.insert(0,'hist/et193')
import broker as br
R=Path('W01'); T=Path('hist/tmp12')
fn=ct.CDLL('et207/conto.so').run_et196
i,p,d=ct.c_int,ct.c_void_p,ct.c_double
fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i,p,p,i];fn.restype=i
models={'UNICA':('U','F',0),'U-A':('U','A',0),'U-M':('U','M',0),'X':('D','A',1),'UO':('U','F',1),'U-AO':('U','A',1)}
for b in ['D','E14','E0013','E0414']:
 for t in 'FA':
  for o in [0,1]:
   if (b,t,o)!=('D','A',1):models[b+'-'+t+'O'*o]=b,t,o
assert len(models)==21
S=[];C=[];A=[];PA=[];O=[];L=[];P=[]
orig=pd.read_csv('et207/mesi.csv').set_index(['ramo','modello','scenario'])
for m in ['TR','USA','EU']:
 q={k:np.ascontiguousarray(v) for k,v in np.load(T/f'prices_{m}.npz').items()}
 day=pd.DatetimeIndex(q['dates']);n=len(day);c=len(q['tickers'])-2;mo=np.flatnonzero(~day.to_period('M').duplicated())
 assert len(mo)==83 and mo[-1]==n-1
 years=(day[-1]-day[0]).days/365.2425
 tr=m=='TR'
 if tr:
  axes=np.load('conto_TR/assi.npz');assert np.array_equal(axes['names'],q['tickers'][:-2]) and np.array_equal(axes['dates'],q['dates'])
  z=np.load('conto_TR/barre.npz');op,lo,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
  pc=z['pc'];div=np.nan_to_num(div)
  ok=(op>0)&np.isfinite(op)&(pc>0)
  mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
  for k,v in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',lo),('observed',ok),('low_observed',ok)]:q[k][:,:c]=v
 book=br.Broker(q,q['bm'].item())
 if tr:
  confirm=book._buffers[2];confirm[:,:c]=np.where(np.isfinite(confirm[:,:c]),cl,np.nan)
 buf=(br._Fill*(8*n))();arr=np.ctypeslib.as_array(buf)
 fixed=np.full((n,2),.055);zero=np.zeros(n,np.int32);cap=q['g']
 for tag in ['C','A']:
  for f,a,b in [(T/f'weekly_{m}_{tag}.csv','ultimo_esito','mese'),(T/tag/'din.csv','ultimoEsito','cutoff'),(T/tag/'freno.csv','fine','mese')]:
   df=pd.read_csv(f);ok=df[a]<=df[b] if b=='cutoff' else df[a]<df[b];assert ok.all();L.append([m,tag,f.name,len(df),ok.sum()])
  sig=dict(np.load(f'priv/segnali_{m}_{tag}.npz'));ix=sig['ix']
  cal=day[ix].to_period('M');ix0=ix[~cal.duplicated()];assert len(ix0)==82
  pairs=sig['U0'][ix0]
  if tag=='C':prior=pairs;old=ix0
  else:
   for j,(x,y) in enumerate(zip(prior,pairs)):
    PA.append([m,str(cal[j]),str(day[old[j]].date()),str(day[ix0[j]].date()),len((set(x)&set(y))&set(range(c)))])
  sched=np.isin(np.arange(n),ix).astype('u1')
  brake=np.load(T/tag/f'dist_{m}.npy')
  for model,(b,t,o) in models.items():
   ids,w,mode,alert=[sig[b+str(h)] for h in range(4)]
   if not o:alert=zero
   dist={'F':fixed,'A':brake,'M':(brake+.055)/2}[t]
   book._buffers[5][:]=mode
   def run(N):
    book._market.days=N;out=np.zeros((4,N));cnt=np.zeros((3,N),np.int32)
    ac=np.zeros(N,np.int32);diag=np.zeros((N,13));fac=np.ones((N,3))
    nt=fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*[u//dist.itemsize for u in dist.strides],dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,2*lag,1,1,out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,sched.ctypes.data,ac.ctypes.data,0,10000.,int(tr),1.,.05 if tr else 0.,impact,slip,diag.ctypes.data,None,None,None,fac.ctypes.data,0,None,None,0)
    assert 0<nt<=len(arr) and nt==cnt[0].sum()
    f=arr[:nt].copy();k=f['day'];ii=f['id'];qty=f['quantity'];nav=out[0]
    u,j=np.unique(ii,return_inverse=True);h=np.zeros((N,len(u)));np.add.at(h,(k,j),qty);h=h.cumsum(axis=0)
    cash=10000-np.bincount(k,qty*f['price']+f['fee'],minlength=N).cumsum()
    assert h.min()>-1e-6 and cash.min()>-1e-6
    if tr:
     assert abs(qty-qty.round()).max()<1e-7
     np.testing.assert_allclose(nav[1:],cash[:-1]+(h[:-1]*mark[1:N,u]).sum(1),atol=1e-6,rtol=0)
     nav[1:]+=np.cumsum((h[:-1]*div[1:N,u]).sum(1))
    return nav,f
   for sc,lag,impact,slip in [('base',0,.0015,.001),('caro',0,.003,.001),('ritardo',1,.0015,.001),('insieme',1,.003,.002)]:
    if sc!='base' and model not in list(models)[:5]:continue
    nav,f=run(n);r=np.diff(np.log(nav[mo]));dd=1-nav/np.maximum.accumulate(nav)
    if sc=='base' and model in list(models)[:5]:
     for end in mo[[12,36,48,72]]:
      v,g=run(int(end+1));assert np.array_equal(g,f[f['day']<end]) and np.array_equal(nav[:end+1],v)
      P.append([m,tag,model,str(day[end].date()),len(g)])
    if not tr and model!='U-M':
     name={'insieme':'congiunto','caro':'costo'}.get(sc,sc)
     z=np.load(f'priv/{m}_{tag}_{model}_{name}.npz')
     err=max(abs(z['nav']-nav));assert err<1e-6,(m,model,err)
     A.append([m,tag,model,sc,'ET206-R NAV',err])
    if tr and (tag,model,sc) in orig.index:
     err=max(abs(orig.loc[tag,model,sc].values-np.expm1(r)));assert err<1e-8,(model,tag,sc,err)
     A.append([m,tag,model,sc,'ET207 rendimenti',err])
    if tr and tag=='C' and sc=='base' and model!='U-M':
     z=pd.read_csv(f'results206/lean/{model}_3_std.csv')
     err=max(abs(z.nav.values-nav));assert err<1e-6,(model,err)
     g=pd.read_csv(f'results206/lean/{model}_3_std.fills')
     for col in f.dtype.names:np.testing.assert_allclose(f[col],g[col],atol=1e-7,rtol=0)
     A.append([m,tag,model,sc,'LEAN NAV e ordini',err])
    if tr and sc=='base' and model=='U-A':
     for a in f:O.append([tag,str(day[a['day']].date()),q['tickers'][a['id']],a['quantity'],a['price'],a['fee'],a['stop'],vol[a['day'],a['id']]])
    S.append([m,tag,model,sc,*r])
    C.append([m,tag,model,sc,nav[-1],np.expm1(r.sum()/years)*100,dd.max()*100,len(f),sum(f['stop']),sum(f['fee']),np.expm1(r[:72].sum()*365.2425/(day[mo[72]]-day[0]).days)*100,np.expm1(r[72:].sum())*100])
  print(m,tag,C[-1],flush=True)
for nm,data,cols in [('conti',C,'area ramo modello scenario finale CAGR DD ordini stop costi CAGR25 YTD26'),('date',L,'area ramo file righe valide'),('replica',A,'area ramo modello scenario verifica errore'),('coppie',PA,'area mese data_C data_A comuni'),('ordini',O,'ramo data ISIN quote prezzo costi stop volume'),('prefissi',P,'area ramo modello fine ordini'),('serie',S,'area ramo modello scenario '+' '.join(map(str,day[mo[:-1]].to_period('M'))))]:
 pd.DataFrame(data,columns=cols.split()).to_csv(R/(nm+'.csv'),index=False)
