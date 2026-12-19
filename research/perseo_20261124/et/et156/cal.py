from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logit,expit
from scipy.optimize import minimize
D=Path('et156')
a=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
def calibrate(v,y,w,prior):
    x=logit(np.clip(v,1e-8,1-1e-8))
    def fun(t):
        z=t[0]+t[1]*x
        e=w*(expit(z)-y)
        return w@(np.logaddexp(0,z)-y*z)+.5*np.sum((t-prior)**2),np.array([e.sum(),e@x])+t-prior
    fit=minimize(fun,prior,jac=True,bounds=[(None,None),(0,None)],method='L-BFGS-B',options={'ftol':1e-12})
    assert fit.success
    return fit.x
out=[];pars=[]
for m,g in a.groupby('m'):
 for target in ['A','L']:
    for scope,mask in [('all',g.R>0),('R50',g.R<=50),('R20',g.R<=20),('R10',g.R<=10),('UNICA',g.weight.notna())]:
        b=g[mask].copy()
        b['y']=(b.ret<(0 if target=='A' else b.med)).astype(int)
        if scope=='all':globalfit={}
        for dt,t in b[b.date>='2024'].groupby('date'):
            h=b[(b.end<dt)&b.ret.notna()]
            assert len(h)>0 and h.end.max()<dt
            w=1/h.groupby('date').R.transform('size').values
            prior=np.array([0.,1.]) if scope=='all' else globalfit[dt]
            beta=calibrate(h[target+'P'].values,h.y.values,w,prior)
            if scope=='all':globalfit[dt]=beta
            pars.append([m,scope,target,dt,len(h),h.date.nunique(),h.end.max(),*beta])
            v=t[['m','date','ticker','end','ret','R','ORIG','r63','ridge','y','missing']].copy()
            v.loc[v.ret.isna(),'y']=np.nan
            v['scope']=scope;v['target']=target
            for k in ['freq','Z','P','M','G','H']:v[k]=t[target+k]
            v['local']=h.y.mean()
            v['CAL']=expit(beta[0]+beta[1]*logit(v.P.clip(1e-8,1-1e-8)))
            out.append(v)
pd.DataFrame(pars,columns='m scope target date n dates last intercept slope'.split()).to_csv(D/'calibration.csv',index=False)
pd.concat(out).to_csv(D/'scores.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.16g')
