from calcola import *
def draw(h):
 gen=np.random.default_rng(20261221+h)
 start=gen.integers(34,size=(4000, int(np.ceil(34/h))))
 return ((start[...,None]+np.arange(h))%34).reshape(4000,-1)[:,:34]
def sources():
 z=[]
 for m in markets:
  val,months,_=streams(m);openings=val[:,:,0][:,:,months[24:]]
  z.append(np.diff(openings,axis=2)/openings[:,:,:-1])
 return np.stack(z)
a=sources()
I,J=zip(*pairs)
def spread(values):
 comps=np.stack([np.median(values[:,:,:90],axis=2),values[:,:,90]],axis=2)
 return (comps[:,:,:,I]-comps[:,:,:,J]).reshape(len(comps),-1)
def run():
 rows=[]; undefined=[]
 labels=[(k,g,models[u],models[v],f) for k in markets for g in ['panieri','catalogo'] for u,v in pairs for f in ['Sharpe','Sortino']]
 base=spread(ratios(a,12)[None])[0]
 for h in [6,3,12]:
  draws=draw(h)
  # Calcolo diretto a blocchi. Il campione rimane comune a tutti i conti anche per Sortino.
  ls=[];nr=[];bad=[]
  for d in np.array_split(draws,160):
   z=np.take(a,d,axis=3).transpose(3,0,1,2,4)
   vals=ratios(z,12)
   ls.append(spread(vals));nr.append((z<0).sum(axis=-1));bad.append((~np.isfinite(vals)).sum(axis=-1))
  diff=np.concatenate(ls);nneg=np.concatenate(nr);count=np.concatenate(bad)
  whole=np.isfinite(diff).all(1);sd=diff[whole].std(0,ddof=1)
  assert (sd>0).all() and (whole==(count.sum(axis=(1,2,3))==0)).all()
  maxdev=np.max(abs(diff[whole]-base)/sd,axis=1)
  cv=np.quantile(maxdev,.95,method='higher')
  lo=base-cv*sd;hi=base+cv*sd
  point=np.percentile(diff[whole],[2.5,97.5],axis=0)
  print('h',h,'valid',whole.sum(),'undefined',count.sum(),'ratio min neg',nneg[whole].min(),'samples with 1 or 2 low event count',(nneg[whole].min(axis=(1,2,3))<=2).sum(),'critical',cv,'clear',((hi<0)|(lo>0)).sum(),flush=True)
  for j,(m,g,b,c,f) in enumerate(labels):
   rows.append([h,m,g,b,c,f,whole.sum(),np.sum(np.isfinite(diff[:,j])),base[j],sd[j],cv,lo[j],hi[j],point[0,j],point[1,j],(1+np.sum(maxdev>=abs(base[j])/sd[j]))/(1+len(maxdev))])
  for i,m in enumerate(markets):
   for name,sl in groups[:2]:
    for j,key in enumerate(models):
     n=nneg[:,i,sl,j]
     undefined.append([h,m,name,key,n.min(),np.count_nonzero(n==0),np.sum(n.min(1)==0),np.sum(n.min(1)==1),np.sum(n.min(1)==2)])
 pd.DataFrame(undefined,columns='blocco area gruppo strategia minNeg casiNulli campioniNulli campioniMin1 campioniMin2'.split()).to_csv(dst/'campioni.csv',index=False)
 pd.DataFrame(rows,columns='blocco area gruppo strategia riferimento indice validiComuni validiQui differenza sd critico lo hi p025 p975 pMax'.split()).to_csv(dst/'bande.csv',index=False,float_format='%.14g')
if __name__=='__main__':run()
