"""ET189. Ricostruzione delle sei strategie e stress isolati con il motore originale."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'et188'))
from conti import *
from broker import _Fill
P=root/'tmp189';P.mkdir(exist_ok=True)
OUT=HERE/'out';OUT.mkdir(exist_ok=True)
keys=['UNICA','F7','E14','E0013','DIN','UNICA']
labels=keys[:-1]+['UNICA+O_7']
pairs=[(2,0),(3,0),(4,0),(3,2),(5,0)]
def linked(z,f,nav,start):
 i=f['day'].astype(int);u,j=np.unique(f['id'],return_inverse=True)
 h=np.zeros((z.n,len(u)));flows=np.zeros_like(h)
 np.add.at(h,(i,j),f['qty']);h=h.cumsum(0)
 np.add.at(flows,(i,j),f['qty']*f['price']+f['fee'])
 px=z.q['O'][:,u]
 pnl=h[:-1]*px[1:]-np.r_[np.zeros((1,len(u))),h[:-2]]*px[:-1]-flows[:-1]
 e=np.max(abs(pnl.sum(1)-np.diff(nav)))
 assert e<1.e-6
 ret=np.diff(nav)/nav[:-1]
 coef=np.divide(np.log1p(ret),ret,out=np.ones_like(ret),where=ret!=0)/nav[:-1]
 log=(pnl[start:]*coef[start:,None]).sum(0)
 err=abs(log.sum()-np.log(nav[-1]/nav[start]))
 assert err<1.e-10
 a=np.zeros(z.cash);a[u]=log
 return a,e,err
def run(m):
 z=market(m);n=z.n;start=z.months[24];day=z.days.strftime('%Y-%m-%d').to_numpy(str)
 tt=z.q['tickers'][:z.cash];families=pd.read_csv(W/f'families_{m}.csv').set_index('ticker').loc[tt]
 fam=families.family.to_numpy(int)
 ref=np.load(TEMP/f'conti_{m}.npz');ks=ref['k'];A=ref['avvisi'];v=ref['y']
 assert np.array_equal(ref['r'],IR) and list(ref['scenari'])==SC and list(ref['modes'])==modes and list(ref['names'])==names
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf);mask=np.load(W/f'mask_{m}.npy')
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 left=np.unique(np.r_[start,z.ix[(z.ix>=start)&(z.ix<n-1)],n-1])
 assert left[0]==start
 navs=np.zeros((91,6,4,n));orig=np.empty((91,6,4,81));alloc=np.zeros((91,6,z.cash))
 rows=[];stats=[];fills=[];sizes=[];clock=time.time();acts=np.zeros_like(navs,dtype='i2')
 def sim(b,ids,w,al,sc,what,tag,refid=-1):
  key=keys[b];t=goal[key][0]
  y,nav,ac,f=compute(z,t,key,r,ids,w,sc,al,plan,buf,arr)
  st=check(z,key,r,sc,f,nav,mask)
  if what=='origine':
   i=names.index(key);h=modes.index('O_7') if b==5 else 0
   np.testing.assert_array_equal(y,v[j,i,h,sc])
   navs[j,b,sc]=nav;orig[j,b,sc]=y;acts[j,b,sc]=ac
   fills.append(f);sizes.append(len(f));e=er=0
   if sc==0:alloc[j,b],e,er=linked(z,f,nav,start)
  else:
   assert np.array_equal(navs[j,b,sc,:start+1],nav[:start+1])
   if what=='avviso':assert not ac[tag+sc//2]
   rows.append([j,b,refid,sc,what,tag,y[9],y[10],int(y[11]),y[13],int(y[75])])
   code=zstd.ZstdCompressor(level=3).compress(f.tobytes())
   stream.write(struct.pack('<I',len(code)));stream.write(code)
   e=er=0
  stats.append([what,*st,e,er])
 with (P/f'eseguiti_{m}.zst').open('wb') as stream:
  for j,r in enumerate(IR):
   goal={k:(t,ids,w) for k,t,ids,w in goals(m,r) if k in keys}
   for b,key in enumerate(keys):
    t,ids,w=goal[key];al=np.zeros(n,np.int32)
    if b==5:al[ks]=A[j,names.index(key),modes.index('O_7')]
    for sc in range(4):sim(b,ids,w,al,sc,'origine',0)
    # Solo gli identificativi con peso positivo possono modificare i target.
    # Per tutte le altre esclusioni l'identità è esatta, inclusi gli altri panieri.
    active=(ids<z.cash)&(w>0)&(np.arange(n)[:,None]>=start)&(np.arange(n)[:,None]<n-1)
    target=ids[active];scs=[0] if r else range(4)
    for f in np.unique(target):
     wt=w.copy();wt[active&(ids==f)]=0
     for sc in scs:sim(b,ids,wt,al,sc,'etf',int(f))
    for f in np.unique(fam[target]):
     members=np.unique(target[fam[target]==f])
     if len(members)<2:continue
     wt=w.copy();wt[np.isin(ids,members)&active]=0
     for sc in scs:sim(b,ids,wt,al,sc,'famiglia',int(f))
    if b==5:
     for sc in scs:
      for d in np.flatnonzero(acts[j,b,sc])-sc//2:
       al2=al.copy();al2[d]=0
       sim(b,ids,w,al2,sc,'avviso',int(d),0)
    elif b in [2,3,4]:
     for c in ([0,2] if b==3 else [0]):
      _,ri,rw=goal[keys[c]]
      for d,end in zip(left[:-1],left[1:]):
       sl=slice(d,end)
       if np.array_equal(ids[sl],ri[sl]) and np.array_equal(w[sl],rw[sl]):continue
       ids2=ids.copy();w2=w.copy();ids2[sl]=ri[sl];w2[sl]=rw[sl]
       for sc in scs:sim(b,ids2,w2,al,sc,'piano',int(d),c)
   if (j+1)%15==0 or not r:print(m,j+1,len(stats),round(time.time()-clock,1),'s',flush=True)
 x=pd.DataFrame(rows,columns='j b c sc tipo tag cagr dd ordini spese azioni'.split())
 x.to_csv(P/f'esclusioni_{m}.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 np.savez_compressed(P/f'percorsi_{m}.npz',nav=navs,orig=orig,contrib=alloc,actions=acts,r=IR,tickers=tt,family=fam,descr=families.ident.fillna('').to_numpy(str),dates=day,months=z.months,labels=labels,scenari=SC,orders=np.concatenate(fills),sizes=sizes,intervals=left)
 ss=pd.DataFrame(stats,columns='prova ordini errNav errFee errPrezzo cassa quote errPnL errLog'.split())
 au=ss.groupby('prova').agg(dict(ordini='sum',errNav='max',errFee='max',errPrezzo='max',cassa='min',quote='min',errPnL='max',errLog='max'))
 au.insert(0,'percorsi',ss.groupby('prova').size());au.insert(0,'area',m);au.ordini=au.ordini.astype(int)
 au.to_csv(OUT/f'audit_{m}.csv',float_format='%.13g')
if __name__=='__main__':
 if not all((W/f'plans_{m}_BOTH.npz').exists() for m in M):combine()
 setup();load6()
 for m in (sys.argv[1:] or ['TR','USA','EU']):run(m)
