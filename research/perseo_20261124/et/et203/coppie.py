"""Riselezione ET182 sui mandati ammissibili. Cluster riformati per esclusione, priorità esterne bloccate."""
import sys
sys.path.insert(0,"et195")
from base195 import R,T,sectors,idx as valid_idx,masks as masks195,drop,sys
sys.path.insert(0,str(R/'et182'))
from select182 import *
T=R/"tmp203"
def dense(job):
 m,sec=job
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 raw=carica(m);names=pd.Index(raw['names']);n=len(names)
 z=np.load(W/f'prices_{m}.npz');days=pd.DatetimeIndex(z['dates']);start=days.searchsorted('2022-01-03')
 hist=pd.DatetimeIndex(raw['dates']);offset=hist.get_loc(days[0]);assert hist[offset:offset+len(days)].equals(days)
 cl=raw['close'];op=raw['open'];vol=raw['volume'];l=np.log(cl)
 lr=np.diff(l,axis=0,prepend=np.nan)
 mom=np.clip(np.log(op[1:]/cl[:-1]),-.1,.1)+np.clip(np.log(cl[1:]/op[1:]),-.1,.1)
 cat=metadata(m).loc[names];fam=pd.factorize(cat.family)[0];assert fam.min()>=0
 ords=ranks(m,fam,names)
 p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip').query('market==@m')
 p=p[p.date<str(days[-1].date())].reset_index(drop=True)
 alg=load_fc().query('market==@m')
 fc={dt:a.set_index('ticker').reindex(names) for dt,a in alg.groupby(alg.date.str[:7])}
 ix=days.get_indexer(pd.to_datetime(p.date));assert (ix>=0).all() and (p.known<p.date).all()
 assert np.array_equal(ix,np.flatnonzero(z['events'][:-1]))
 base=np.vstack((np.ones(n,bool),np.load(W/f'mask_{m}.npy')))[valid_idx]
 masks=np.tile(base,(5,1));allowed=masks[90]
 zz=np.load(T/f'lista_{m}.npz');dyn=zz['scelta']
 assert np.array_equal(zz['tickers'],names) and np.array_equal(zz['dates'],days)
 assert np.array_equal(names,pd.read_csv(W/f'families_{m}.csv').ticker)
 swap=np.tile(np.load(R/f'tmp195/scambi_{m}.npy')[0],(5,1,1))
 nd=len(masks);focus=nd
 layers=['D','NO_CLUSTER']
 pack={k:np.zeros((nd if k=='D' else focus,len(p),14),float) for k in layers}
 modes={k:np.zeros((len(a),len(days)),np.uint8) for k,a in pack.items()}
 ops=[]
 ref=np.load(R/f'tmp202b/coppie_{m}_0.npz')
 assert np.array_equal(ref['ix'],ix)
 # Al lato riassegnato di A corrisponde il titolare scelto all'ingresso del codice.
 def decide(i,e,k,typ,order,mask):
  j=i%91;v=i//91
  x=pack[typ][j,e,:2].astype(int)
  last=pack[typ][j,e-1,:2].astype(int)
  old=pack[typ][i,e-1,:2].astype(int)
  chosen=[int(old[np.where(last==t)[0][0]]) if t in last else -1 for t in x]
  fresh=[t for t in range(2) if chosen[t]<0]
  for t in fresh:
   other=chosen[1-t] if chosen[1-t]>=0 else x[1-t]
   pool=order[mask[order]&(fam[order]!=fam[other])]
   if fam[x[t]]!=fam[other]:
    assert mask[x[t]] and avail[x[t]]
    pool=np.r_[x[t],pool[pool!=x[t]]]
   assert len(pool)>0
   yes=dyn[1,k,pool]
   if v==2:pos=int(np.argmax(yes))
   else:pos=int(len(pool)>1 and not yes[0] and yes[1])
   chosen[t]=int(pool[pos])
   if typ=='NO_CLUSTER':
    ops.append([i,e,k,t,int(x[t]),int(pool[0]),chosen[t],len(pool),int(yes[0]),int(yes[pos]),int(not yes.any()),pos])
  assert fam[chosen[0]]!=fam[chosen[1]]
  return chosen
 for e,row in enumerate(p.itertuples()):
  k=ix[e]; end=ix[e+1] if e+1<len(ix) else len(days); h=offset+k
  if pd.isna(row.a):
   for a in pack.values():a[:,e,:2]=n
   continue
  d=row.date[:7];g=fc.get(d); ra=ords[d]
  avail=np.isfinite(cl[h-1]) & (np.isfinite(lr[h-126:h]).sum(0)>=100)
  if g is not None:
   avail=g.ok.to_numpy(bool)
   pred=g.p.to_numpy(float);sign=g.sign.to_numpy(float)
  else:pred=sign=np.full(n,np.nan)
  ha=lr[h-126:h]
  js,cs,_=cluster_sample(ha,avail & allowed)
  cid=np.arange(n)+n;cid[js]=cs
  u,v,jj,hh=names.get_indexer([row.origin_a,row.origin_b,row.a,row.b])
  assert min(u,v,jj,hh)>=0
  # U109 esprime una priorità di fonte esterna, conservata solo se ammissibile.
  # Prima del 2022 la copertura del donatore originario prevale sul filtro a 100 giornate.
  if k<start:avail[[u,v,jj,hh]]=True
  adv=np.nanmedian(vol[h-63:h]*cl[h-63:h],axis=0)
  rr=np.full(n,np.inf);rr[ra]=np.arange(len(ra))
  order=np.lexsort((np.arange(n),-np.nan_to_num(adv),rr))
  order=order[avail[order]];assert len(order)>=2
  alts={a:order[fam[order]==fam[a]] for a in [u,v]}
  mom63=l[h-1]-l[h-64]
  momo=order[np.argsort(-np.nan_to_num(mom63[order],nan=-1e8),kind='stable')]
  ampl=order[np.argsort(-np.nan_to_num(pred[order],nan=-1),kind='stable')] if g is not None else order
  strict=np.isfinite(cl[h-1])&(vol[h-1]>0)&(np.isfinite(lr[h-126:h]).sum(0)>=120)
  # Ordinamento relativo e prime dieci famiglie sono sempre rifatti sul filtro.
  sl=(lr[h-63:end+offset-1])
  @lru_cache(None)
  def pair(a,b):
   r=sl[:,[a,b]];ok=np.isfinite(r).all(1);x,y=np.where(ok[:,None],r,0.).T
   def mov(t):
    s=np.r_[0.,np.cumsum(t)];return s[63:]-s[:-63]
   z0=mov(ok);x1=mov(x);y1=mov(y)
   rho=(z0*mov(x*y)-x1*y1)/np.sqrt((z0*mov(x*x)-x1*x1)*(z0*mov(y*y)-y1*y1))
   rho[z0<45]=np.nan
   dif=l[h-1,[a,b]]-l[h-1-np.array([21,63,126])][:,[a,b]]
   cv=dif[:,0]-dif[:,1]
   turns=(rho<.7).astype(np.uint8)
   return rho[0],turns,cv
  @lru_cache(None)
  def fav(a,b):
   r=mom[h-64:h-1][:,[a,b]];r=r[np.isfinite(r).all(1)]
   s=r[:,0].sum()-r[:,1].sum()
   return .5 if len(r)<50 or abs(s)<1e-12 else 2/3 if s>0 else 1/3
  fj,fh=jj,hh
  current=masks & np.repeat(dyn[:,k],91,axis=0)
  assert (current<=masks).all()
  for i,mask in enumerate(current):
   neworder=order;newra=ra
   jj,hh=swap[i,e]
   possible=jj>=0
   orank=neworder[mask[neworder]]
   ranked=newra[mask[newra]]
   top=set()
   for t in ranked:
    top.add(fam[t])
    if len(top)>=10:break
   # Identità rilevanti e varianti autonome
   for typ in layers if i<focus else ['D']:
    if typ!='D' and k<start:
     pack[typ][i,e]=pack['D'][i,e];modes[typ][i,k:end]=modes['D'][i,k:end];continue
    opt=orank;ind=typ in ['ORIG','TOP2']
    if typ=='MOM':opt=momo[mask[momo]]
    if typ=='AMPL':opt=ampl[mask[ampl]]
    if typ=='STRICT':
     opt=opt[strict[opt]]
     if len(opt)<2:opt=orank
    chosen=[-1,-1]
    if not ind:
     for t,x in enumerate((u,v)):
      if mask[x] and avail[x] and (typ!='STRICT' or strict[x]):chosen[t]=x
     if typ!='NO_EQ':
      for t,x in enumerate((u,v)):
       if chosen[t]>=0:continue
       for y in alts[x]:
        if mask[y] and (typ!='STRICT' or strict[y]):chosen[t]=y;break
    for t in range(2):
     if chosen[t]>=0:continue
     other=chosen[1-t]
     for trial in range(2):
      for y in opt:
       if other>=0 and (other==y or (typ!='NO_FAMILY' and fam[y]==fam[other])):continue
       if other>=0 and not trial and typ not in ('NO_CLUSTER','TOP2') and cid[y]==cid[other]:continue
       chosen[t]=y;break
      if chosen[t]>=0:break
    a,b=chosen
    if min(a,b)<0 or a==b:
     assert i>=91
     pack[typ][i,e,:2]=n
     continue
    assert mask[a] and mask[b]
    # Conferme e riserva calcolate con il calendario ORIG dell'area.
    same=a==u and b==v
    wa=fav(a,b)
    applied=False
    if possible and typ!='NO_F7' and same and mask[jj] and mask[hh] and avail[jj] and avail[hh]:
     rh=pair(jj,hh)[0]
     if not (rh>=.80 and np.isfinite(row.trend) and not (fam[jj] in top and fam[hh] in top)):
      a,b=jj,hh;applied=True
    if i//91 in (2,3) and days[k].year>=2024:
     a,b=decide(i,e,k,typ,order,mask)
     if a==pack[typ][i%91,e,0] and b==pack[typ][i%91,e,1]:
      pack[typ][i,e]=pack[typ][i%91,e]
      modes[typ][i,k:end]=modes[typ][i%91,k:end]
      continue
     wa=fav(a,b);same=False;applied=False
    assert mask[a] and mask[b] and a!=b
    rho,rm,cv=pair(a,b)
    cf=(fam[a] in top and fam[b] in top)
    reserve=(rho>=.80 and not cf and pd.notna(row.trend))
    wa2=.5+np.sign(wa-.5)*.25 if np.isfinite(cv).all() and min(cv[[0,2]]*np.sign(wa-.5))>0 else wa
    pack[typ][i,e]=[a,b,wa,wa2,reserve,same,applied,cf,pred[a],pred[b],sign[a],sign[b],mom63[a],mom63[b]]
    modes[typ][i,k:end]=rm
 for typ in layers:
  if sec==0:
   arch=np.load(W/f'plans_{m}_{typ}.npz')
   np.testing.assert_array_equal(pack[typ][:91],arch["plan"][valid_idx])
   np.testing.assert_array_equal(modes[typ][:91],arch["mode"][valid_idx])
  ii=pack[typ][:,:,:2].astype(int)
  assert np.column_stack((masks,np.ones(nd,bool)))[np.arange(nd)[:,None,None],ii].all()
 for key,v in [('D',pack['D']),('N',pack['NO_CLUSTER']),('d',modes['D']),('n',modes['NO_CLUSTER'])]:
  np.testing.assert_array_equal(v[:182],ref[key][np.r_[0:91,182:273]])
 pd.DataFrame(ops,columns='j piano seduta lato proposta primo scelto disponibili primoB sceltoB nessunB distanza'.split()).to_csv(T/f'eventi_{m}.csv',index=False)
 np.savez_compressed(T/f'coppie_{m}_{sec}.npz',D=pack['D'],N=pack['NO_CLUSTER'],d=modes['D'],n=modes['NO_CLUSTER'],ix=ix)
 print('scelte',m,sectors[sec],flush=True)

if __name__=='__main__':
 import multiprocessing as mp
 with mp.get_context('fork').Pool(3) as pool:pool.map(dense,[(m,0) for m in ['TR','EU','USA']])
