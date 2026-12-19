import numpy as np,pandas as pd
from pathlib import Path
D=Path('et170')
brier=[];alerts=[];directions=[];plans=[];econ=[];shock=[];years=[]
def div(x,y):return x/y if y else np.nan
for m in ['USA','EU','TR']:
 rng=np.random.default_rng(169);a=np.load(D/f'pred_{m}.npz')['a']
 j,d,i,w,y,r,eff,gap,night,intra,area,s=a[:,:12].T
 old=np.load(f'et168/pred_{m}.npz')['a']
 assert np.allclose(old[:,:5],a[:,:5],equal_nan=True)
 del old
 ok=np.isfinite(r);hot=(r>=1.5)&(eff>=.7);up=y>0
 edges=np.r_[0,np.where(np.diff(d))[0]+1,len(d)]
 N=np.repeat(np.diff(edges),np.diff(edges));rank=np.zeros((len(a),8),int)
 high=np.zeros(len(a),bool);group=np.zeros(len(a),int)
 for b,(l,h) in enumerate(zip(edges,edges[1:])):
  rank[l:h]=np.argsort(np.argsort(-a[l:h,16:24],axis=0,kind='stable'),axis=0)
  high[l:h]=s[l:h]>np.nanmedian(s[l:h])
  group[l:h]=10*b+np.argsort(np.argsort(s[l:h]))*10//(h-l)
 boot=((rng.integers(34,size=(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 def sums(x):return np.bincount(j.astype(int)-24,weights=x,minlength=34)
 def band(x):return np.quantile(x,[.025/3,1-.025/3])
 def comp(x,y):
  X=sums(x);Y=sums(y);return X[boot].sum(1)/Y[boot].sum(1).clip(1)
 assert a.shape[1]==32 and (eff[ok]<=1.000001).all()
 valid=ok&np.isfinite(night+intra)
 assert np.allclose((night+intra)[valid],np.log1p(y[valid]))
 for t,(name,event) in enumerate(zip(['wide','efficient','both','strict'],[r>=1.5,eff>=.7,hot,(r>=2)&(eff>=.8)])):
  masks=[('all',ok)]
  for scope,mask in masks:
   losses=np.array([sums(mask*(np.clip(a[:,12+4*k+t],0,1)-event)**2) for k in range(3)])
   gain=100*(1-losses[2][boot].sum(1)/losses[1][boot].sum(1))
   brier.append([m,name,scope,mask.sum(),event[mask].sum(),event[mask].mean(),*(losses.sum(1)/mask.sum()),100*(1-losses[2].sum()/losses[1].sum()),*band(gain)])
   for k,model in enumerate(['vol','full']):
    for pct in ([5,10,20] if t==2 else [10]):
     alarm=rank[:,4*k+t]<np.ceil(N*pct/100)
     frac=np.bincount(group,weights=alarm)/np.bincount(group).clip(1)
     ref=frac[group]
     cases=[('standard',mask,event)]
     for key,u,e in cases:
      z=u&alarm;hit=z&e
      alerts.append([m,name,scope,key,model,pct,u.sum(),e[u].sum(),e[u].mean(),z.sum(),hit.sum(),e[z].mean(),div(hit.sum(),e[u].sum()),div(ref[u&e].sum(),ref[u].sum()),(alarm&~ok).sum()])
 alarm=rank[:,6]<np.ceil(N*.1)
 for year in range(3):
  u=ok&(j>=24+12*year)&(j<36+12*year)
  years.append([m,2024+year,u.sum(),hot[u].sum(),hot[u].mean(),(u&alarm).sum(),hot[u&alarm].sum(),hot[u&alarm].mean()])
 for key,sel in [('true',hot),('alerts',alarm),('hits',alarm&hot),('other',~alarm),('open',w>0),('all',ok)]:
  u=sel&ok&(y!=0)
  v1=u&valid&np.isfinite(gap)
  for sign in [1,-1]:
   b=v1&(sign*y>0)
   shock.append([m,key,sign,b.sum(),gap[b].mean(),night[b].mean(),intra[b].mean(),np.log1p(y[b]).mean(),(sign*gap[b]>0).mean(),(sign*area[b]>0).mean(),(sign*intra[b]>0).mean()])
  for col,model in [(25,'general'),(27,'special'),(30,'end'),(31,'area')]:
   buy=a[:,col]>=(a[:,col-1] if col<30 else 0)
   pos=u&up;neg=u&~up
   ba=(buy[pos].mean()+(~buy[neg]).mean())/2
   ci=band((comp(buy&pos,pos)+comp(~buy&neg,neg))/2)
   directions.append([m,key,model,u.sum(),up[u].mean(),(y[u]>=.03).mean(),(y[u]<=-.03).mean(),y[u].mean(),ba,*ci,(u&buy).sum(),up[u&buy].mean(),up[u&~buy].mean(),area[u&buy].mean(),area[u&~buy].mean(),y[u&buy].mean(),y[u&~buy].mean()])
 veto=alarm&(a[:,27]<a[:,26])
 paths=[];arr=[]
 for b in range(24,58):
  ix=(j==b)&(w>0);W=w[ix];Y=y[ix];Z=veto[ix];cash=W@Z
  row=[m,b,len(W),ok[ix].sum(),hot[ix].sum(),alarm[ix].sum(),(hot&alarm&ix).sum(),Z.sum(),cash]
  if not np.isfinite(Y).all():plans.append(row+[np.nan]*6);continue
  delta=-(W*Z)@Y
  order=rng.random((1000,len(W))).argsort(1)
  ww=W[order];cut=np.minimum(ww,(cash-(ww.cumsum(1)-ww)).clip(0))
  assert np.allclose(cut.sum(1),cash)
  ctrl=-(cut*Y[order]).sum(1);paths.append(ctrl)
  row.extend([W@Y,delta,ctrl.mean(),(Y>=.03).sum(),((Y>=.03)&Z).sum(),((Y<=-.03)&Z).sum()])
  plans.append(row);arr.append(row)
 t=np.array([r[2:] for r in arr],float)
 paths=np.array(paths);np.save(D/f'paths_{m}.npy',paths)
 delta=t[:,8];cash=t[:,6]
 econ.append([m,len(t),*t[:,:6].sum(0),cash.mean(),*t[:,10:].sum(0),t[:,7].mean()*1e4,delta.mean()*1e4,(delta*1e4+30*cash).mean(),paths.mean()*1e4,(paths.mean(0)<delta.mean()-1e-12).mean(),(np.ptp(paths,axis=1)>1e-10).sum()])
def save(name,data,cols):pd.DataFrame(data,columns=cols.split()).to_csv(D/(name+'.csv'),index=False,float_format='%.9g')
save('brier',brier,'m target scope n events base freq vol full gain_pct lo hi')
save('alerts',alerts,'m target scope key model pct n events base alerts hits precision recall matched missing')
save('years',years,'m year n events base alerts hits precision')
save('gap',shock,'m key sign n gap night intra total gap_agree area_agree intra_agree')
save('direction',directions,'m key model n positive up3 down3 mean ba lo hi buy up_buy up_sell area_buy area_sell ret_buy ret_sell')
save('plans',plans,'m j openings valid events alarms hits cut cash unica delta random strong lost avoided')
save('economic',econ,'m plans openings valid events alarms hits cut cash strong lost avoided unica_bp delta0 delta30 random0 beat flexible')
