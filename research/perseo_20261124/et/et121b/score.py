from freeze import *
import numpy as np
x=pd.read_csv(out/'choices.csv')
f=load('forecast')
o=load('outcome')
a=x.merge(o,on=key+['ticker'],validate='m:1').merge(f,on=key+['ticker'],validate='m:1')
assert len(a)==3132 and a.ok.all() and a.rep.all()
a['month']=a.date.str[:7]
a['rule']=a.rose+a.selector
a['new_orig']=(a.position>2)
a['new_model']=(a.rep_p>2)
a['from_outside']=a.position.gt(10)
a['recovered']=a.from_outside&a.up
a['extra_down']=a.from_outside&a.dn
h=a[a.complete].copy()
cols=['valid','up','dn','best','absolute','new_orig','new_model','from_outside','recovered','extra_down']
t=h.groupby(['market','month','rule'])[cols].sum().reset_index()
t.to_csv(out/'months.csv',index=False)
assert len(t)==170*9
t['balance']=t.up-t.dn
t['missing']=2-t.valid
t['hit']=t.up>0
t['plans']=1
wide=t.pivot(index='month',columns=['market','rule'],values='valid')
common=wide.index[wide.eq(2).all(axis=1)]
r=[]
for tag,v in [('all',t),('since24',t[t.month>='2024']),('paired',t[t.month.isin(common)])]:
    g=v.groupby(['market','rule']).sum(numeric_only=True).reset_index()
    g['sample']=tag
    r.append(g)
pd.concat(r).to_csv(out/'summary.csv',index=False)
z={}
for val in ['up','balance']:
    w=t.pivot(index='month',columns=['market','rule'],values=val).loc[common]/2
    for m in ['USA','EU','TR']:
        u=w[m]
        for j in 'OPS':
            for k in 'OV':
                z[m,val,'P-'+k+'|'+j]=u['P'+j]-u[k+j]
            if j!='O':
                z[m,val,'interaction_'+j]=z[m,val,'P-O|'+j]-z[m,val,'P-O|O']
z=pd.DataFrame(z)
assert z.shape[1]==48
n=len(z);A=z.to_numpy();avg=A.mean(0)
b=[]
for l in (6,3,12):
    rng=np.random.default_rng(20261212)
    ix=(rng.integers(n,size=(12000,(n+l-1)//l,1))+np.arange(l))%n
    bs=np.concatenate([A[i].mean(1) for i in np.array_split(ix.reshape(len(ix),-1)[:,:n],40)])
    sd=bs.std(0,ddof=1);valid=(sd>1e-14)&(n>=24)
    q=np.quantile(np.abs((bs[:,valid]-avg[valid])/sd[valid]).max(1),.95) if valid.any() else np.nan
    for i,(market,metric,test) in enumerate(z.columns):
        err=q*sd[i] if valid[i] else np.nan
        b.append(dict(market=market,metric=metric,test=test,block=l,n=n,mean=avg[i],lo=avg[i]-err,hi=avg[i]+err,
                      omit3=np.sort(A[:,i])[:-3].mean()))
b=pd.DataFrame(b);b.to_csv(out/'bands.csv',index=False,float_format='%.12g')
print('Common',n,'excluded',sorted(set(t.month)-set(common)))
print(pd.concat(r).query("sample=='all'").to_string(index=False))
print('excludes zero',b[(b.lo>0)|(b.hi<0)])
print(b[(b.block==6)&b.test.str.contains('interaction')].round(4).to_string(index=False))
