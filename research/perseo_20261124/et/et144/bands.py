import pandas as pd,numpy as np
rng=np.random.default_rng(144)
t=pd.read_csv('et144/monthly.csv');z=pd.read_csv('et144/monthly_rankR.csv')
out=[]
for l in (3,6,12):
    idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
    w=np.array([np.bincount(i,minlength=34) for i in idx])
    for m,h in t.groupby('m'):
        h=h.set_index('date').sort_index()
        assert len(h)==34 and h.index.str[:7].nunique()==34
        a={}
        for c,b in [('A_A','A_base_A A_q'),('B_B','B_base_B B_P'),('up_AB','up_p'),('C_C','C_mid'),('plus_plus','plus_base_plus'),('minus_minus','minus_base_minus'),('D_D','D_base_D')]:
            s='_bs' if c in ['A_A','B_B','up_AB'] else '_mae'
            for r in b.split():a[c+' vs '+r]=h[r+s]-h[c+s]
        for c in ['C_rho','D_rho']:a[c]=h[c]
        u=z[z.m==m];e={}
        for c in ['A','B']:
            p=u.pivot(index='date',columns='k',values=c)
            for k in ['top5','top10','top20','top50']:e[c+k]=p[k]-p['all']
        for k,g in u[~u.k.str.startswith(('top','all'))].groupby('k'):e[k]=g.set_index('date').pct-.5
        for fam,d in [('main',a),('E',e)]:
            x=pd.DataFrame(d).reindex(h.index)
            n=x.count().values;mu=x.mean().values
            den=w@x.notna().values.astype(float)
            with np.errstate(invalid='ignore'):boot=(w@x.fillna(0).values)/den
            keep=n>=24
            ok=np.isfinite(boot[:,keep]).all(axis=1)
            sd=boot[ok][:,keep].std(axis=0,ddof=1)
            assert min(sd)>0
            q=np.quantile(np.max(abs((boot[ok][:,keep]-mu[keep])/sd),axis=1),.95)
            half=np.full(len(n),np.nan);half[keep]=sd*q
            for i,c in enumerate(x):
                out.append([m,fam,l,c,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
pd.DataFrame(out,columns='m family block metric months delta low high omitted'.split()).to_csv('et144/bands.csv',index=False,float_format='%.10g')
