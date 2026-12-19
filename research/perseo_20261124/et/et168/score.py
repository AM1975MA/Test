import numpy as np,pandas as pd
from pathlib import Path
D=Path('et168')
stats=[];economic=[];plans=[];briers=[];years=[]
for m in ['USA','EU','TR']:
 rng=np.random.default_rng(168)
 a=np.load(D/f'pred_{m}.npz')['a']
 j,day,ids,w,y,peak=a[:,:6].T
 ok=np.isfinite(y);hold=abs(y)<=.003;up=y>=.03
 edges=np.r_[0,np.where(np.diff(day)!=0)[0]+1,len(a)]
 assert np.all(np.diff(day)>=0)
 boot=((rng.integers(34,size=(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 def sums(x):return np.bincount(j[ok].astype(int)-24,weights=x[ok],minlength=34)
 def band(x):return np.quantile(x,[.025/3,1-.025/3])
 losses=np.array([sums((s.clip(0,1)-hold)**2) for s in a[:,6:].T])
 labels=['freq','context','vol','full']
 for name,l in zip(labels,losses):
  briers.append([m,name,ok.sum(),hold.sum(),l.sum()/ok.sum(),100*(1-l.sum()/losses[2].sum()),*band(100*(1-l[boot].sum(1)/losses[2][boot].sum(1)))])
 ranks=np.empty((len(j),3),int)
 for l,r in zip(edges[:-1],edges[1:]):
  ranks[l:r]=np.argsort(np.argsort(-a[l:r,7:],axis=0,kind='stable'),axis=0)
 np.savez_compressed(D/f'ranks_{m}.npz',ranks=ranks.astype('i4'))
 for pct in [10,20,30]:
  lengths=np.diff(edges);k=np.ceil(lengths*pct/100).astype(int)
  masks=ranks<np.repeat(k,lengths)[:,None]
  assert np.all(masks.sum(0)==sum(k))
  base=np.repeat(k/lengths,lengths)
  for name,z in zip(['all','random','context','vol','full'],[np.ones(len(j)),base,*masks.T]):
   z=z.astype(float)*ok
   row=[m,pct,name,z.sum(),z@hold,z@hold/z.sum(),z@hold/hold.sum()]
   for event in [y>=.02,up,y>=.05,peak>=.03,y<=-.03]:
    row.extend([z@event,z@event/(event&ok).sum()])
   stats.append([*row,z@up/z.sum(),(z@np.nan_to_num(y))/z.sum(),(z@abs(np.nan_to_num(y)))/z.sum()])
  if pct!=20:continue
  for year in range(3):
   sel=(j>=24+12*year)&(j<36+12*year)&ok
   for name,z in zip(labels[1:],masks.T):
    ix=sel&z
    years.append([m,2024+year,name,ix.sum(),hold[ix].mean(),up[ix].sum(),up[sel].sum(),up[ix].sum()/up[sel].sum()])
  for name,z in zip(labels[1:],masks.T):
   paths=[];arr=[]
   for b in range(24,58):
    ix=(j==b)&(w>0)
    W=w[ix];Y=y[ix];Z=z[ix]
    assert len(W)>0 and W.sum()<=1.00001
    if not np.isfinite(Y).all():
     plans.append([m,b,name,len(W),Z.sum(),False,W@Z,*[np.nan]*6]);continue
    cash=W@Z;delta=-(W*Z)@Y
    order=rng.random((1000,len(W))).argsort(1)
    ww=W[order];cut=np.minimum(ww,(cash-(ww.cumsum(1)-ww)).clip(0))
    assert np.allclose(cut.sum(1),cash)
    ctrl=-(cut*Y[order]).sum(1);paths.append(ctrl)
    row=[m,b,name,len(W),Z.sum(),True,cash,W@Y,delta,ctrl.mean(),(Y>=.03).sum(),((Y>=.03)&Z).sum(),(Z& (abs(Y)<=.003)).sum()]
    plans.append(row);arr.append(row)
   t=np.array([r[3:] for r in arr],float)
   paths=np.array(paths);np.save(D/f'paths_{m}_{name}.npy',paths)
   d=t[:,5];cash=t[:,3]
   economic.append([m,name,len(t),t[:,0].sum(),t[:,1].sum(),(cash>0).sum(),cash.mean(),t[:,7].sum(),t[:,8].sum(),t[:,9].sum(),t[:,4].mean()*1e4,*[(d*1e4+c*cash).mean() for c in [0,15,30]],paths.mean()*1e4,(paths.mean(0)<d.mean()-1e-12).mean(),(np.ptp(paths,axis=1)>1e-10).sum()])
def save(name,data,cols):pd.DataFrame(data,columns=cols.split()).to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
save('brier',briers,'m model n hold brier gain_pct lo hi')
save('filters',stats,'m pct model n hold precision recall up2 loss2 up3 loss3 up5 loss5 peak3 losspeak down3 avoid3 risk3 mean absmean')
save('years',years,'m year model n precision lost total loss')
save('economic',economic,'m model plans openings excluded affected cash strong lost neutral unica_bp delta0 delta15 delta30 random0 beat flexible')
save('plans',plans,'m j model openings excluded complete cash unica delta random strong lost neutral')
