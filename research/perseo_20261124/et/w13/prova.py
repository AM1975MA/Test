from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,warnings
B=Path('W13');W=Path('W10');sys.path.insert(0,str(W.resolve()))
import pesi,conto,conto13 as c
warnings.filterwarnings('ignore',category=RuntimeWarning)
trail=ct.CDLL(str(B.resolve()/'trail.so')).targets
trail.argtypes=[ct.c_int]*5+[ct.c_void_p]*10+[ct.c_int]*4+[ct.c_void_p]*2
trail.restype=None
sc={'base':{},'ritardo1':dict(lag=1),'combinato':dict(lag=1,volume=.01,bp=30,slip=50),'ritardo2':dict(lag=2),'costi30':dict(bp=30),'stop50':dict(slip=50),'volume1':dict(volume=.01),'liquido':dict(liquid=True),'liquido_stress':dict(liquid=True,lag=1,bp=30,slip=50,volume=.01)}
supp='--liquido' in sys.argv
if supp:
 B=B/'supp';B.mkdir(exist_ok=True)
 sc={k:dict(v,liquid=True) for k,v in sc.items() if not k.startswith('liquido')}
keys=['RU','RE','HU','HE']
pools={'WF':keys,'WF_R':keys[:2],'WF_H':keys[2:],'WF_U':keys[::2],'WF_E':keys[1::2]}
def sh(r):return np.sqrt(252)*r.mean()/r.std(ddof=1)
def ret(v):return v[1:]/v[:-1]-1
def run_area(m):
 q=c.carica(m);d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
 start,end=mo[48],mo[82];n=len(d);assert end==n-1
 oc,lo,pc,obs,_,med,div=c.griglia(m,m=='TR')
 yrs=(d[end]-d[start]).days/365.2425
 tk=pd.Index(q['tickers']);N=len(tk)
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
  offset=pd.DatetimeIndex(raw['dates']).get_loc(d[0])
  assert np.array_equal(raw['names'],tk[:-2])
  l=np.log(raw['close']);o=np.log(raw['open']);vol=raw['volume'][offset:offset+n]
 if m=='TR':vol=np.load('conto_TR/barre.npz')['raw'][:,:,4]
 lr=np.diff(l,axis=0,prepend=np.nan)
 pesi.offset=offset;pesi.l=l;pesi.mom=np.clip(o[1:]-l[:-1],-.1,.1)+np.clip(l[1:]-o[1:],-.1,.1)
 def build(ix,pp,last=n,pari=False):
  take=ix<last;ix=ix[take].copy();pp=pp[take].copy()
  day=np.arange(ix[0],last);p=pp[ix.searchsorted(day,'right')-1]
  rho=pesi.corr(lr[offset+day[:,None,None]-np.arange(63,0,-1)[None,:,None],p[:,None,:]])
  mode=np.zeros(last,'u1');mode[ix[0]:]=rho<.7
  wt=pesi.weights(ix,pp,pp,np.zeros(len(ix),bool),rho[ix-ix[0]])
  pair=np.ascontiguousarray(np.where((wt[:,0]<.5)[:,None],pp[:,::-1],pp))
  u=np.maximum(wt[:,0],1-wt[:,0])
  r=lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],pair[:,None,:]]
  both=np.isfinite(r).all(2);s=np.nanstd(np.where(both[:,:,None],r,np.nan),axis=1,ddof=1)
  state=2*(u>.7)+((s[:,0]>s[:,1])|(both.sum(1)<42))
  info=np.c_[u,u,state,wt[:,1]]
  out={}
  for code in (['P'] if pari else ['U','E']):
   e=code=='E';digit=np.array([0,0,1,3] if e else [0]*4,'i4')
   vec=[ix,pair,info,q['C'],q['low_observed'],q['width'],q['recover'],digit,np.zeros(len(ix),'u1'),np.ones(len(ix))]
   assert all(v.flags.c_contiguous for v in vec) and ix.dtype==pair.dtype==np.int64 and (pair>=0).all() and (pair<N-2).all()
   ids=np.empty((last,2),'i8');w=np.empty((last,2))
   trail(last,N,mo[24],int(ix[0]),len(ix),*[t.ctypes.data for t in vec],2 if e else 1,0,1,1,ids.ctypes.data,w.ctypes.data)
   ids[:ix[0]]=N-2;w[:ix[0]]=0.
   cap=q['g'][:last];shock=np.ones(last,bool)
   if pari:
    ids[ix[0]:]=p;w[ix[0]:]=.5;cap=np.ones(last);shock[:]=False
   out[code]=(ids,w,mode,np.full(last,e),cap,shock)
  return out
 fit=pd.read_csv(W/f'{m}_fit.csv');a=np.load(W/f'{m}_fit.npz');i=a['I'];R=a['pair'][:,0].copy()
 assert (fit.ultimo_target<fit.ultimo).all() and (fit.ultimo<fit.esecuzione).all() and fit.distanza.min()>=5
 assert d[i].equals(pd.DatetimeIndex(fit.esecuzione))
 f=pd.read_csv('rebuild/'+m+'F7.csv',parse_dates=['date','known']).dropna(subset=['a','b']).set_index('date')
 u=pd.read_csv('W09/'+m+'_piani.csv',parse_dates=['date','known']).set_index('date')
 assert u.ordine.all() and u.data_ok.all() and (u.known<u.index).all() and (f.known<f.index).all()
 f=f[f.index<d[-1]]
 assert f.index.equals(u.index)
 def names(z):return tk.get_indexer(z[['a','b']].values.ravel()).reshape(-1,2)
 f=f[f.index.to_period('M')>=d[i[0]].to_period('M')];h=f[~f.index.to_period('M').duplicated()]
 j=d.get_indexer(h.index);assert (j>=0).all() and (d[j].to_period('M')==d[i].to_period('M')).all()
 ix=np.maximum(i,j);H=names(h);U=names(u.loc[h.index])
 raw=np.load(W/f'{m}_obiettivi.npz');lib={};records=[]
 for label,clock,pp in [('R',ix,R),('H',ix,H),('N',ix,U),('T',j,H),('V',d.get_indexer(f.index),names(f)),('X',i,R)]:
  assert (np.diff(clock)>0).all() and (clock>=0).all()
  z=build(clock,pp)
  for tag,val in z.items():lib[label+tag]=val
  if label in ['R','H']:lib[label+'P']=build(clock,pp,pari=True)['P']
  if label=='X':
   for k in ['U','E']:
    for idx,field in enumerate('ids weights mode brake cap shock'.split()):
     np.testing.assert_array_equal(z[k][idx],raw['R10_'+('UNICA' if k=='U' else 'E0013')+'_'+field])
  if label in ['R','H']:
   for cut in mo[48:82]:
    small=build(clock,pp,cut+1)
    for k in z:
     for old,new in zip(z[k],small[k]):np.testing.assert_array_equal(old[:cut+1],new)
 for key in keys:
  tag=('R10' if key[0]=='R' else 'H')+('_UNICA' if key[1]=='U' else '_E0013')
  lib['O'+key]=tuple(raw[tag+'_'+field] for field in 'ids weights mode brake cap shock'.split())
 for k in range(len(ix)):
  records.append([m,d[ix[k]],d[i[k]],d[j[k]],h.known.iloc[k],*tk[R[k]],*tk[U[k]],*tk[H[k]],int(set(H[k])!=set(U[k])),int(set(H[k])==set(R[k]))])
 pd.DataFrame(records,columns='area comune Ridge storico noto R1 R2 U1 U2 F1 F2 cambiaF7 uguali'.split()).to_csv(B/f'{m}_date.csv',index=False)
 def run(key,a,b,scenario,old=False):
  ids,w,mode,br,cap,shock=lib[key]
  dist=q['dist'] if br.all() else .055 if not br.any() else np.where(br[:,None],q['dist'],.055)
  if key.endswith('P'):dist=2.
  kw=dict(dict(intere=1,slip=10),**sc[scenario])
  if old:return conto.simula(m,ids,w,mode,dist,cap,a,b,shock=shock,**kw)
  return c.simula(m,ids,w,mode,dist,cap,a,b,shock=shock,vols=vol,**kw)
 assert all(len(lib[k][0])==n for k in keys)
 # Espansione mensile. Non si apre nessuna posizione al limite della finestra.
 if supp:pools['WF_O']=['OHU','OHE']
 sel=[];intern=[];plans={k:[] for k in pools};prev={}
 for t in range(48,82):
  cut=mo[t-1];assert cut<mo[t]-5
  stats={}
  for key in keys+(['OHU','OHE'] if supp else []):
   scores=[]
   for scenario in list(sc)[:3]:
    v,orders,*_=run(key,mo[27],cut,scenario)
    assert orders['day'].max()<cut
    if (key,scenario) in prev:
     y,fills=prev[key,scenario];np.testing.assert_array_equal(v[:len(y)],y);np.testing.assert_array_equal(orders[orders['day']<mo[t-2]],fills)
    prev[key,scenario]=v,orders
    scores.append(sh(ret(v)))
   stats[key]=min(scores);intern.append([m,d[mo[t]],d[cut],key,*scores,stats[key]])
  for name,pool in pools.items():
   chosen=max(pool,key=stats.get);plans[name].append(chosen);sel.append([m,d[mo[t]],d[cut],name,chosen,stats[chosen]])
 def save(rows,fields,label):pd.DataFrame(rows,columns=fields.split()).to_csv(B/f'{m}_{label}.csv',index=False)
 save(sel,'area mese fino modello scelta score','scelte');save(intern,'area mese fino candidato base ritardo1 combinato score','interni')
 # Il nuovo gestore parte solo alla data comune del nuovo piano.
 changes=ix[-34:];assert (changes>=mo[48:82]).all() and (changes<mo[49:83]).all()
 for k,plan in plans.items():
  times=j[-34:] if k=='WF_O' else changes
  ixday=np.clip(times.searchsorted(np.arange(n),'right')-1,0,33)
  lib[k]=tuple(np.stack([lib[key][f] for key in plan])[ixday,np.arange(n)] for f in range(6))
 rows=[];curves={};orders={};monthly=[];bad=[]
 nav10=np.load(W/f'{m}_nav.npz');fills10=np.load(W/f'{m}_ordini.npz')
 for key in lib:
  for scenario in sc:
   if not supp and key not in keys+list(pools) and scenario not in ['base','combinato','ritardo1']:continue
   if key.startswith('O') and not supp:
    tag=('R10' if key[1]=='R' else 'H')+('_UNICA_' if key[2]=='U' else '_E0013_')+scenario
    a1,a2,_=run(key,start,end,scenario,True)
    np.testing.assert_array_equal(nav10[tag],a1);np.testing.assert_array_equal(fills10[tag],a2)
   v,fills,lim,retry,ill=run(key,start,end,scenario)
   if scenario=='base' and key in keys+['WF']:
    for cut in mo[49:82]:
     v1,f1,*_=run(key,start,cut,scenario)
     np.testing.assert_array_equal(v[:len(v1)],v1);np.testing.assert_array_equal(fills[fills['day']<cut],f1)
   lab=key+'_'+scenario;curves[lab]=v;orders[lab]=fills
   r=ret(v);dd=(1-v/np.maximum.accumulate(v)).max()
   ii=fills['day'].astype(int);jj=fills['id'].astype(int);qty=fills['qty'];amt=qty*fills['price']
   assert (ii>=start).all() and (ii<end).all() and (np.rint(qty)==qty).all()
   vv=vol[ii,jj];adv=med[ii,jj]
   out=(~np.isfinite(vv))|(abs(qty)>vv)
   cross=pd.DataFrame({'i':ii,'j':jj,'q':abs(qty),'v':vv}).groupby(['i','j']).agg({'q':'sum','v':'first'})
   for (k,a),b in cross[(cross.q>cross.v)|cross.v.isna()].iterrows():bad.append([m,key,scenario,d[k],tk[a],b.q,b.v])
   cash=10000-np.bincount(ii-start,amt+fills['fee'],minlength=len(r)).cumsum()
   exposure=1-cash/v[1:]
   rows.append([m,key,scenario,(v[-1]/10000)**(1/yrs)-1,sh(r),np.sqrt(252)*r.mean()/np.sqrt(np.mean(np.minimum(r,0)**2)),dd,np.std(r,ddof=1)*np.sqrt(252),v[-1],len(ii),fills['stop'].sum(),fills['fee'].sum(),(np.abs(amt)/v[ii-start]).sum()/yrs,lim,retry,ill,out.sum(),out[qty<0].sum(),((cross.q>cross.v)|cross.v.isna()).sum(),(abs(qty)>.1*adv).sum(),exposure.mean()])
   for t,y in enumerate(np.diff(np.log(v[mo[48:]-start]))):monthly.append([m,key,scenario,str(d[mo[48+t]].to_period('M')),y])
 save(rows,'area modello scenario CAGR Sharpe Sortino DD vol finale ordini stop costi rotazione limitati rinvii esclusi oltre vendite_oltre giorni_titolo_oltre sopra10med esposizione_con_crediti','conti')
 save(bad,'area modello scenario giorno titolo quantita volume','volumi')
 save(monthly,'area modello scenario mese logret','mesi')
 for name,z in [('nav',curves),('ordini',orders)]:np.savez_compressed(B/f'{m}_{name}.npz',**z)
 print(m,'ok',len(rows),flush=True)
if __name__=='__main__':run_area(sys.argv[1])
