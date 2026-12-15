"""ET47–48. Fit historical-only predictors with the archived ET40 estimation rules."""
from pathlib import Path
import sys,inspect
path=Path(__file__).resolve().parent
sys.path.insert(0,str(path.parent/'et40'))
from books import *
import models
import input46 as data
from input46 import G,F,E,B
BASIC=['C','K','KX','H']
GROUPS=dict(P=F,U=F,J=F,**G,OLD=B,NEW=E,RN=['rn_'+k for k in F],LAG=['lag_'+k for k in F])
SUB=['LO','LX','D1','D2']
MIX={'T':(['LO','D1','D2','J'],'V'),'Z':(['KX',*G.keys(),'J'],'W')}
RULES=BASIC+list(GROUPS)+SUB+['T','V','Z','W']
CONTRASTS=[('P','C'),('U','K'),('J','KX')]+[(g,'KX') for g in G]+[('J','LO'),('LO','LX'),('T','V'),('T','J'),('Z','W'),('Z','KX')]
# Keep the ET40 model, dropping unused market columns only. Relabel to consecutive integers.
def restricted_fit():
    src=inspect.getsource(models.fit)
    for old,new in [('groups=np.eye(3)[mg]','ng=int(mg.max())+1;groups=np.eye(ng)[mg]'),('for j in range(3)','for j in range(ng)'),('zip(MARKETS,mass)','zip(MARKETS[:ng],mass)')]:
        assert src.count(old)==1
        src=src.replace(old,new)
    env=dict(vars(models))
    exec(compile(src,'<subset46>','exec'),env)
    return env['fit']
partial_fit=restricted_fit()
@lru_cache(maxsize=1)
def inputs():
    t=frame().query('alt=="real"').copy()
    f=t.merge(data.read('signals'),on='date',validate='many_to_one')
    assert len(f)==246 and (f.fx<f.close).all() and (f.close<f.date).all() and (f.cutoff<f.date).all()
    return f.sort_values(['mi','market']).reset_index(drop=True)
def spec(rule):
    method=rule if rule in BASIC else 'C' if rule=='P' else 'K' if rule=='U' else 'KX'
    return method,FEAT+(REG if method=='KX' else [])+GROUPS.get(rule,F if rule in ['D1','D2','LO'] else [])
def fitone(f,i,rule,dest=None,verify=True):
    names=MARKETS
    if dest is not None:
        donors=[m for m in MARKETS if m!=dest]
        names=sorted([dest]+([donors[int(rule[-1])-1]] if rule in ['D1','D2'] else []))
    subset=f[f.market.isin(names)]
    tr=subset[subset.mi<i-1].copy();obs=subset[subset.mi==i].copy()
    assert len(tr)==(i-1)*len(names) and tr.mi.max()==i-2 and tr.end.max()<obs.date.min()
    tr['group']=pd.Index(names).get_indexer(tr.market)
    obs['group']=pd.Index(names).get_indexer(obs.market)
    if dest is not None:obs=obs[obs.market==dest]
    method,cols=spec(rule)
    v,info=partial_fit(tr,obs,method,cols,verify)
    if verify and len(names)==3 and i in (24,54,81):
        np.testing.assert_allclose(fit(tr,obs,method,cols,False)[0],v,atol=1.e-12,rtol=0.)
    return obs,v,info,tr.end.max(),'+'.join(names)
def one(job):
    rule,dest=job;f=inputs();rows=[]
    for i in range(24,82):
        obs,v,info,last,markets=fitone(f,i,rule,dest)
        if i in (24,32,54,65,81):
            np.testing.assert_allclose(v,fitone(f[f.mi<=i],i,rule,dest,False)[1],atol=1.e-12,rtol=0.)
        for o,(w,d,p,av,bv) in zip(obs.itertuples(),v):
            rows.append(dict(rule=rule,market=o.market,month=o.month,mi=i,date=o.date,until=last,end=o.end,train=markets,steps=info['iter'],D=o.D,net=o.diff,event=o.event,w=w,pred=d,prob=p))
    return rows
def loss(df):
    return np.maximum(df.D,0)**2*(1-2*df.w)**2+np.minimum(df.D,0)**2*(2*df.w)**2
def combine(a):
    rows=[];coefs=[]
    for m in M:
        sub=a[a.market==m].copy()
        for rule,(pool,equal) in MIX.items():
            z=sub.pivot(index='mi',columns='rule',values='loss')[pool]
            for i in range(24,82):
                hist=z[z.index<i-1].tail(24)
                g=sub[sub.mi==i].set_index('rule').loc[pool]
                assert g.end.nunique()==1 and g.D.nunique()==1 and g.date.nunique()==1
                assert len(hist)==min(24,max(0,i-25))
                if len(hist):assert sub[sub.mi.isin(hist.index)].end.max()<g.date.iloc[0]
                for lab in [equal,rule]:
                    u=np.ones(len(pool))
                    if lab==rule and len(hist)>=12 and hist.values.mean()>0:u=1./(hist.sum(0).values+12*hist.values.mean())
                    u/=u.sum()
                    row=g.iloc[0].to_dict();row.update(rule=lab,train='mix',steps=0)
                    for key in ['w','prob','pred']:row[key]=u@g[key].values
                    rows.append(row)
                    if lab==rule:
                        coefs.extend(dict(market=m,month=MONTH[i],method=rule,component=k,share=weight,used=len(hist),latest=MONTH[hist.index[-1]] if len(hist) else '') for k,weight in zip(pool,u))
    return pd.DataFrame(rows),pd.DataFrame(coefs)
def main():
    inputs()
    jobs=[(r,None) for r in BASIC+list(GROUPS)]+list(product(SUB,M))
    with ProcessPoolExecutor(5) as pool:
        a=pd.DataFrame(sum(list(pool.map(one,jobs)),[]))
    a['loss']=loss(a);mix,w=combine(a)
    for i in (26,36,37,48,64):
        v,z=combine_prefix(a,i)
        np.testing.assert_allclose(mix[mix.mi==i][['w','pred','prob']].values,v,atol=1.e-12,rtol=0.)
    a=pd.concat([a,mix],ignore_index=True);a['loss']=loss(a)
    a['mse']=(a.pred-a.net)**2;a['brier']=(a.prob-a.event)**2
    assert a.w.between(0,.5+1.e-14).all() and len(a)==len(RULES)*174 and not a.duplicated(['rule','market','mi']).any()
    assert a[['loss','mse','brier']].notna().all().all()
    ref=read40('summary').query("rule in @BASIC").set_index(['market','rule'])
    means=a.groupby(['market','rule'])[['loss','w']].mean().loc[ref.index]
    np.testing.assert_allclose(means,ref[['err','avg_w']],atol=1e-12,rtol=0.)
    data.write(a.sort_values(['market','rule','mi']),'forecasts');data.write(w,'weights')
    print('forecasts',len(a),'max Huber steps',a.steps.max(), 'checks passed')
def combine_prefix(a,i):
    values=[]
    for m in M:
        past=a[(a.market==m)&(a.mi<i-1)]
        for rule,(pool,equal) in MIX.items():
            hist=past[past.rule.isin(pool)].pivot(index='mi',columns='rule',values='loss').reindex(columns=pool).tail(24)
            x=a[(a.market==m)&(a.mi==i)].set_index('rule').loc[pool,['w','pred','prob']].values
            s=np.ones(len(pool))
            if len(hist)>=12 and hist.sum().sum()>0:s=1/(hist.sum().values+12*hist.mean().mean())
            values.extend([x.mean(axis=0),np.average(x,weights=s,axis=0)])
    return np.stack(values),None
if __name__=='__main__':main()
