import numpy as np,pandas as pd
for m,dt in [('USA','2020-06'),('EU','2026-10')]:
 z=np.load('../adm/'+m+'.npz');h=pd.DatetimeIndex(z['dates']);nom=z['names'];op,cl=[pd.DataFrame(z[k],index=h,columns=nom) for k in ['op','cl']]
 gap=op/cl.ffill().shift()-1
 ref=pd.read_csv('../W07/'+m+'_mom.csv');p=ref[ref.date.str.startswith(dt)].iloc[0]
 gp=gap.loc[dt]
 print(m,p.a,p.b)
 print(pd.DataFrame(dict(gapA=gp[p.a],gapB=gp[p.b],ud1=(gp<-.01).mean(1),uneg=(gp<0).mean(1),pari=(gp[p.a]+gp[p.b])/2,mom=(gp[p.a]*(1+p.MOMENTO)+gp[p.b]*(2-p.MOMENTO))/3)).iloc[6:15])
