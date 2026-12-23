"""Diagnostic only, no refitting. Crosscheck with an alternative vectorized implementation."""
import pandas as pd,numpy as np
from scipy.stats import rankdata
rows=[];details={};ctrl=pd.read_csv('sc/cover.csv')
for m in ['TR','EU','USA']:
 ref=np.load('priv2/'+m+'.npz');x=ref['X'];t=x[:,-1].astype(int);f=x[:,2].astype(int)
 y=np.load('priv3/y'+m+'.npy');a=np.load('privsc/'+m+'.npz')['scores'];s,r,o=a[:,0],a[:,1],a[:,5]
 for g in ['cat','A2_dec','O_dec','O_10','F7']:
    take=(ref['bits'][-1]&(1<<list(ref['groups']).index(g)))>0
    z=pd.DataFrame(dict(t=t[take],f=f[take],score=abs(o[take]),O=o[take]>=0,S=s[take]>=0,R=r[take]>=0,y=y[take],i=np.flatnonzero(take)))
    by=z.groupby('t').score
    z['useO']=by.rank(method='first',ascending=False)<=np.ceil(by.transform('size')/2)
    z['OR']=z.O.where(z.useO,z.R);z['OS']=z.O.where(z.useO,z.S)
    if g=='cat':details[m]=z[['i','useO','OR','OS']].values.astype(int)
    for subset,sel in [('extreme',abs(z.y)>=.03),('nonzero',abs(z.y)>0),('small',(abs(z.y)>0)&(abs(z.y)<.03))]:
        d=z[sel].copy();d['weight']=1/d.groupby(['t','f']).i.transform('size')
        d.weight/=d.groupby('t').weight.transform('sum')
        w=d.weight;up=d.y>0
        for model in ['S','R','O','OR','OS']:
            good=d[model]==up;p=100*(w*good*up).sum()/(w*up).sum();n=100*(w*good*~up).sum()/(w*~up).sum()
            b=(p+n)/2;old=d.R==up
            rows.append([m,g,subset,model,len(d),up.sum(),(~up).sum(),b,p,n,good.mean()*100,(good&~old).sum(),(~good&old).sum()])
            if subset=='extreme':
                prior=ctrl.query("m==@m and g==@g and scope=='full' and model==@model").iloc[0]
                assert np.isclose(prior.BA,b,atol=1.e-7,rtol=0)
out=pd.DataFrame(rows,columns='m g scope model n rises falls BA up down raw fixed_vs_R lost_vs_R'.split())
out.to_csv('sc/all_signs.csv',index=False,float_format='%.10g')
np.savez_compressed('privsc/catalog_calls.npz',**details)
print(out.query("m=='TR' and g=='cat'").round(2).to_string(index=False))
