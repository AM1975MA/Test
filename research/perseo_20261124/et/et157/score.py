import numpy as np,pandas as pd
from pathlib import Path
D=Path('et157')
rng=np.random.default_rng(157)
cov=[];met=[];cal=[];ci=[]
for m in ['USA','EU','TR']:
    z=dict(np.load(D/(m+'.npz')))
    t=z['t'];g=z['g'];v=z['valid'];ok=np.isfinite(g);e=ok&(abs(g)>=.04)
    year=z['day'][t].astype('U4')
    for key,u in [('all',t>=0),('complete',v),('fallback',~v)]+[(s,year==s) for s in np.unique(year)]:
        cov.append([m,key,u.sum(),len(set(z['j'][u])),sum(u&ok),sum(u&~ok),sum(u&e),sum(u&e&(g>0)),sum(u&e&(g<0)),len(set(t[u&e]))])
    T=t.max()-t.min()+1
    a=t[e]-t.min();y=(g[e]>0).astype(float);p=dict(zip(z['models'],z['p'][e].T));p['half']=y*0+.5
    for key,u in [('all',a>=0),('complete',v[e]),('fallback',~v[e])]+[(s,year[e]==s) for s in np.unique(year)]+[('offset'+str(i),a%5==i) for i in range(5)]:
        if not u.any():continue
        Y=y[u]
        for k,r in p.items():
            q=r[u];pred=q>.5
            sens=pred[Y==1].mean();spec=(~pred[Y==0]).mean()
            bins=np.minimum(9,(q*10).astype(int));ece=0
            for b in np.unique(bins):
                x=bins==b;ece+=x.mean()*abs(q[x].mean()-Y[x].mean())
                if key=='all':cal.append([m,k,b,x.sum(),q[x].mean(),Y[x].mean()])
            met.append([m,key,k,len(q),Y.mean(),q.mean(),np.mean((q-Y)**2),ece,(sens+spec)/2,sens,spec,Y[pred].mean() if pred.any() else np.nan,(pred==Y).mean(),pred.mean()])
    idx=((rng.integers(T,size=(5000,(T+20)//21,1))+np.arange(21))%T).reshape(5000,-1)[:,:T]
    den=np.bincount(a,minlength=T)[idx].sum(1)
    for k,b in [('J','freq'),('J','ET151'),('J','C'),('D','freq'),('C','freq')]:
        diff=(p[k]-y)**2-(p[b]-y)**2
        boot=np.bincount(a,weights=diff,minlength=T)[idx].sum(1)/den
        ci.append([m,k,b,k=='J' and b!='C',diff.mean(),*np.quantile(boot,[.025/6,1-.025/6])])
def save(n,x,col):pd.DataFrame(x,columns=col.split()).to_csv(D/(n+'.csv'),index=False,float_format='%.10g')
save('coverage',cov,'m scope rows tickers observed missing extreme up down days_extreme')
save('metrics',met,'m scope model n up forecast brier ece BA sensitivity specificity precision accuracy positive_calls')
save('calibration',cal,'m model decile n forecast observed')
save('intervals',ci,'m model ref primary delta lower upper')
