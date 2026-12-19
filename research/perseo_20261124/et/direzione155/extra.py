# Sensibilità esplorativa successiva. Nessun riaddestramento.
import pandas as pd,numpy as np
from sklearn.metrics import roc_auc_score
from pathlib import Path
D=Path('direzione155')
a=pd.read_csv(D/'pred.csv.gz')
f=pd.read_csv('et154/panel.csv.gz')
keys=['m','date','ticker']
a=a.merge(f[keys+['rankO','mag']],on=keys,validate='1:1')
assert len(a)==37519
out=[];boot=np.random.default_rng(20261219)
for m,g in a.groupby('m'):
 for scope,t in [('all',g),('R10',g[g.R<=10]),('UNICA',g[g.idx.notna()])]:
    b=t.dropna(subset=['ret']);s=[]
    for dt,z in b.groupby('date'):
        y=z.ret<0
        row=[dt,np.mean((y-z.pct)**2-(y-z.freq)**2),np.mean((y-z.pct)**2-(y-z.z)**2)]
        if y.nunique()==2:row.extend([roc_auc_score(y,z[k]) for k in ['pct','z','R','rankO']])
        else:row.extend([np.nan]*4)
        s.append(row)
    x=pd.DataFrame(s,columns='date db dz pct z R ORIG'.split());n=len(x)
    ix=((boot.integers(n,size=(5000,(n+2)//3,1))+np.arange(3))%n).reshape(5000,-1)[:,:n]
    r=dict(m=m,scope=scope,missing=t.mag.isna().sum(),total=len(t),mixed=x.pct.count(),wins=(x.dz<0).sum(),**x[['pct','z','R','ORIG']].mean().to_dict())
    for k,v in [('freq',x.db),('z',x.pct-x.z),('R',x.pct-x.R),('O',x.pct-x.ORIG)]:
        w=v.values[ix];avg=np.nansum(w,1)/np.maximum(1,np.isfinite(w).sum(1));avg=avg[np.isfinite(w).any(1)]
        r[k+'lo'],r[k+'hi']=np.quantile(avg,[.025,.975])
    out.append(r)
p=pd.DataFrame(out);p.to_csv(D/'extra.csv',index=False);print(p.round(4).to_string(index=False))
