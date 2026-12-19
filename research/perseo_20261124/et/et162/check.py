from pathlib import Path
import pandas as pd,numpy as np
D=Path('et162')
train=pd.read_csv(D/'train.csv')
assert len(train)==306 and (train['last']<train.date).all()
old=pd.read_csv('et161/train.csv').query('model==5').reset_index(drop=True)
q=pd.read_csv(D/'scores.csv')
s=pd.read_csv('et161/quality.csv').query("model==5 and scope=='full'").set_index('m')
for k in ['specific','unit']:
 a=train[train.model==k].reset_index(drop=True)
 for col in ['m','date','last','ntrain','test']:assert a[col].equals(old[col])
assert all(u.ntrain.is_monotonic_increasing for _,u in train.groupby(['m','model']))
rng=np.random.default_rng(162)
rows=[];loss=[]
for m in ['USA','EU','TR']:
 z=dict(np.load(D/(m+'.npz')))
 p=dict(zip(z['models'],z['p'].T));y=z['Y'];M=z['M'];b=z['beta'];dates=z['dates']
 assert np.allclose(p['joint'],z['mp']*b+z['sp'])
 assert np.all(np.isfinite(z['p'])) and np.all(abs(b)<=3)
 assert np.allclose(pd.Series(y).groupby(dates).transform('mean'),M)
 a=q.query("m==@m and scope=='all' and model=='ET161'").iloc[0]
 assert a.n==s.loc[m,'n'] and abs(a.BA-s.loc[m,'BA'])<1e-8
 days,g=np.unique(dates,return_inverse=True)
 Y=np.full((len(days),len(z['tick'])),np.nan);Y[g,z['j']]=y
 H=pd.Series(M).groupby(dates).first().to_numpy()
 for j in rng.choice(np.flatnonzero(g>=68),500,replace=False):
    dt=g[j];xx=H[dt-67:dt-4];yy=Y[dt-67:dt-4,z['j'][j]]
    ok=np.isfinite(xx+yy)
    expected=np.clip(np.polyfit(xx[ok],yy[ok],1)[0],-3,3) if ok.sum()>=42 and xx[ok].var()>1e-12 else 1
    assert abs(expected-b[j])<1e-7
 u=np.isfinite(y)&(dates<'2026-10')
 e1=(b*(z['mp']-M))[u];e2=(z['sp']-(y-b*M))[u]
 tot=np.mean((p['joint'][u]-y[u])**2)
 assert np.allclose(e1+e2,p['joint'][u]-y[u])
 loss.append([m,np.mean(e1**2)/tot,np.mean(e2**2)/tot,2*np.mean(e1*e2)/tot])
 for name,sub in [('renew',u&z['renew']),('other',u&~z['renew']),('all',u)]:
    for k in ['joint','ET161']:
        x=p[k][sub];v=y[sub]
        rows.append([m,name,k,len(x),len(set(dates[sub])),x.mean(),v.mean(),(x>0).mean(),(v>0).mean()])
 print(m,'OK')
pd.DataFrame(loss,columns='m market specific cross'.split()).to_csv(D/'loss.csv',index=False)
pd.DataFrame(rows,columns='m subset model n days pred actual calls up'.split()).to_csv(D/'calendar.csv',index=False)
