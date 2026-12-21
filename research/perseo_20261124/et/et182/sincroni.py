"""Indici sintetici. Valutazione giornaliera sulle date comuni e primo giorno comune del mese."""
from finish import *
from robust import Y
def sync():
 loadpred('train','valid');setup()
 rec=json.loads((OUT/'ricette.json').read_text())
 if (OUT/'post.json').exists():rec['POST']=json.loads((OUT/'post.json').read_text())['spec']
 names=['UNICA','MAIN','EXTRA','MAX900','M_no_shock']+(['POST'] if 'POST' in rec else [])
 dates=[market(m).days[market(m).start:] for m in M];idx=dates[0].intersection(dates[1]).intersection(dates[2])
 assert idx[0]==dates[0][0] and idx[-1]==dates[0][-1]
 first=np.flatnonzero(~idx.to_period('M').duplicated())
 assert len(first)==59
 sm=pd.DataFrame({m:d[~d.to_period('M').duplicated()] for m,d in zip(M,dates)})
 sm['comune']=idx[first];write(sm,'calendario.csv')
 print('Giorni comuni',len(idx),'disallineamenti',sm.nunique(axis=1).gt(1).sum(),flush=True)
 samples=[];mom=[];checks=[];rand=[];plans=[];logs=[]
 ref=pd.read_csv(OUT/'conti.csv.gz')
 if 'POST' in names:ref=pd.concat([ref,pd.read_csv(OUT/'post_conti.csv.gz')],ignore_index=True)
 ref=ref[(ref.r>0)&(ref.scenario=='base')].set_index(['market','r','name'])
 arrays={}
 for m in M:
  s=np.load(OUT/f'nav_{m}.npz');a=s['nav'];ix=dates[M.index(m)].get_indexer(idx)
  for n in names:
   if n in s['strategies']:
    v=a[:,list(s['strategies']).index(n)]
   else:
    recn=Recipe(**rec[n]);v=[]
    for r in range(1,301):
     t=path(m,r,recn.typ);z=t.z
     pr=predcache(recn.typ,r) if recn.pol!='REF' else None
     x=apply(t,pr,recn,details=True)
     logs.append([m,r,n,len(x['fills']),sum(f.day>=z.start for f in x['fills'])])
     v.append(x['nav'][z.start:])
    v=np.stack(v)
    np.savez_compressed(OUT/f'nav_{m}_{n}.npz',days=dates[M.index(m)].values,nav=v)
   np.testing.assert_allclose((v[:,-1]/v[:,0])**(1/Y)-1,[ref.at[(m,r,n),'cagr'] for r in range(1,301)],atol=1.e-10,rtol=0.)
   arrays[m,n]=v[:,ix]
 def summarize(p):
  nav=np.ones((p.shape[1],p.shape[2]))
  for a,b in zip(first[:-1],first[1:]):
   nav[:,a+1:b+1]=nav[:,a,None]*(p[:,:,a+1:b+1]/p[:,:,a,None]).mean(0)
  rr=nav[:,-1]**(1/Y)-1
  dd=1.-np.min(nav/np.maximum.accumulate(nav,axis=1),axis=1)
  mo=nav[:,first];md=1.-np.min(mo/np.maximum.accumulate(mo,axis=1),axis=1)
  return rr,dd,md
 for n in names:
  arr=np.stack([arrays[m,n] for m in M])
  for tag,group in [('USA',[0]),('EU',[1]),('TR',[2]),('EU+TR',[1,2]),('USA+EU',[0,1]),('USA+TR',[0,2]),('MIX',[0,1,2])]:
   p=arr[group]
   rr,dd,md=summarize(p)
   samples.extend(zip([n]*300,[tag]*300,range(1,301),rr,dd,md))
   if tag not in ('MIX','USA+TR'):continue
   ret=p[:,:,first[1:]]/p[:,:,first[:-1]]
   rng=np.random.default_rng(20261221)
   for trial in range(501):
    maps=[np.arange(300)]
    for m in group[1:]:
     maps.append(np.concatenate([rng.permutation(100)+i for i in [0,100,200]]) if trial else np.arange(300))
    mean=np.mean([v[ix] for v,ix in zip(ret,maps)],0)
    nav=np.column_stack([np.ones(300),mean.cumprod(1)])
    retY=nav[:,-1]**(1/Y)-1
    if not trial:np.testing.assert_allclose(retY,rr,atol=1e-10)
    rand.append([n,tag,trial,*np.percentile(retY,[10,50,90]),np.quantile(1.-np.min(nav/np.maximum.accumulate(nav,axis=1),axis=1),.9)])
  print('Sincrono',n,flush=True)
 x=pd.DataFrame(samples,columns='name mix r cagr dd dd_m'.split())
 x=x.join(x[x.name=='UNICA'].set_index(['mix','r']).cagr.rename('ref'),on=['mix','r'])
 x['delta']=x.cagr-x.ref
 write(x,'comuni_conti.csv.gz');rows=[]
 for (n,t),g in x.groupby(['name','mix']):
  for cut,cond in [('all',g.r>0),('train',(g.r-1)%100<70),('valid',(g.r-1)%100>=70)]:
   h=g[cond]
   rows.append([n,t,cut,len(h),*np.percentile(h.cagr,[10,50,90]),*np.percentile(h.dd,[50,90]),np.quantile(h.dd_m,.90),np.median(h.delta),np.mean(h.delta>1e-10)])
 a=pd.DataFrame(rows,columns='name mix split n p10 med p90 dd50 dd90 dd90m medDelta win'.split())
 write(a,'misti_comuni.csv')
 r=pd.DataFrame(rand,columns='name mix trial p10 med p90 dd90m'.split())
 write(r,'permutazioni.csv.gz')
 summary=r[r.trial>0].groupby(['name','mix']).med.quantile([.025,.5,.975]).unstack()
 write(summary.reset_index(),'permutazioni.csv')
 print(a[(a.split=='all')&((a['mix']=='MIX')|(a.name=='EXTRA'))].round(5).to_string(index=False))
if __name__=='__main__':sync()
