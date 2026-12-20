"""Esiti dopo il congelamento. Medie per mese di origine prima dei confronti."""
from common import *
def join(n,ext='.csv'):
    return pd.concat([rd(D/(n+'_'+m+ext)) for m in M],ignore_index=True)
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95) if z.any() else np.nan
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)
def families(data):
    all_bands=[];stability=[];year=[]
    for name,obj in data.items():
        all_bands.append(bands(pd.DataFrame(obj),name))
        for (m,ref),series in obj.items():
            v=series.dropna();x=v.sort_values(ascending=False,kind='stable')
            stability.append(dict(family=name,m=m,ref=ref,n=len(x),mean=x.mean(),positive=(x>0).sum(),
                  zero=(x==0).sum(),best3=' '.join(x.index[:3]),without_best3=x.iloc[3:].mean(),without_worst3=x.iloc[:-3].mean()))
            for yr,t in v.groupby(v.index.str[:4]):
                year.append(dict(family=name,m=m,ref=ref,year=yr,n=len(t),mean=t.mean()))
    return pd.concat(all_bands,ignore_index=True),pd.DataFrame(stability),pd.DataFrame(year)


def local():
    t=read('predictions').merge(read('extension'),on=K,validate='1:1')
    obs=[];coverage=[];alerts=[];scores=[];quality=[];month=[];weak=[];summary=[]
    for m in M:
        d=source(m);g=t[t.m==m]
        label=outcomes(d,g,'2026-11-03')
        v=g.merge(label,on='date',how='left',validate='1:1')
        v['mature']=v.renew.notna();v['scored']=v.available&v.valid.eq(True)
        v['month']=v.date.str[:7]
        z=v[v.scored].copy();k=z.y.to_numpy(int)
        yy=np.eye(4)[k]
        coverage.append(dict(m=m,n=len(v),available=v.available.sum(),mature=v.mature.sum(),scored=len(z),
                no_renewal=(~v.mature).sum(),bad_outcome=(v.mature&v.available&~v.valid.eq(True)).sum(),
                plans=v.plan.nunique(),monthly=v.month.nunique(),first=(z.age==0).sum()))
        for model in ['p','s','f']:
            pr=z[[model+str(i) for i in range(4)]].to_numpy()
            assert np.allclose(pr.sum(1),1) and pr.min()>=0
            z[model+'_brier']=((pr-yy)**2).sum(1)
            z[model+'_joint']=(pr[:,3]-yy[:,3])**2
            z[model+'_hit']=(pr.argmax(1)==k)
        z['p_mse']=((z.pred_a-z.ret_a)**2+(z.pred_b-z.ret_b)**2)/2
        z['s_mse']=(z.ret_a**2+z.ret_b**2)/2
        z['f_mse']=((z['mean']-z.ret_a)**2+(z['mean']-z.ret_b)**2)/2
        cols=[b+'_'+s for b in 'psf' for s in ['brier','joint','mse','hit']]
        for cat,a in [('all',z),('first',z[z.age==0]),('alert',z[z.B==1]),('weak',z[z.weak_a|z.weak_b])]:
            u=a.groupby('month')[cols].mean()
            info=dict(m=m,group=cat,n=len(a),months=len(u),plans=a.plan.nunique(),none=a.y.eq(0).sum(),
                 one=a.y.isin([1,2]).sum(),both=a.y.eq(3).sum(),all_gain=((a.ret_a>0)&(a.ret_b>0)).sum(),
                 avg_joint=a.p3.mean(),real_joint=a.y.eq(3).mean())
            scores.append(dict(**info,**u.mean().to_dict()))
            month.append(u.reset_index().assign(m=m,group=cat))
        for cat,a in [('weak',z),('alert',z[z.B==1])]:
            b=pd.concat([pd.DataFrame(dict(ret=u['ret_'+i],cost=u['cost_'+i],share=u['frac_'+i],
                prob=u['prob_'+i],pred=u['pred_'+i])) for i in 'ab' for u in [a[a['weak_'+i]]]],ignore_index=True)
            persist=(b.ret< -b.cost)&(b.share>=.5)
            almost=(b.ret<=0)&(b.ret>=-b.cost)
            late=(b.ret< -b.cost)&(b.share<.5)
            assert np.array_equal((b.ret>0).astype(int)+persist+almost+late,np.ones(len(b),int))
            weak.append(dict(m=m,group=cat,n=len(b),up=b.ret.gt(0).sum(),small=almost.sum(),brief=late.sum(),persistent=persist.sum(),
                    avg=b.ret.mean(),prob=b.prob.mean(),observed=persist.mean()))
        for name in ['H','S','P','J','D','R']:
            a=v[v[name]!=0];j=z[z[name]!=0]
            match=(j[name]==j.y)
            leg=[]
            for l,b in [('a',1),('b',2)]:
                u=j[j[name].isin([b,3])]
                leg.extend(zip(u['ret_'+l],u['cost_'+l],u['frac_'+l]))
            summary.append(dict(m=m,arm=name,n=len(a),scored=len(j),both=a[name].eq(3).sum(),right=match.sum(),
                    legs=len(leg),cover=sum(f< -c for f,c,r in leg),persist=sum(f< -c and r>=.5 for f,c,r in leg)))
        obs.append(v)
        scores_one=z[K+cols]
        quality.append(scores_one)
    for name,obj in [('labels',pd.concat(obs,ignore_index=True)),('losses',pd.concat(quality,ignore_index=True)),
              ('coverage',coverage),('scores',scores),('weak',weak),('by_month',pd.concat(month,ignore_index=True)),
              ('choices',summary)]:save(obj,name+'.csv')
    bm=read('by_month')
    data={}
    for group in ('all','first'):
        for family in ['brier','joint','mse']:
            res={}
            for m in M:
                u=bm[(bm.m==m)&(bm.group==group)].set_index('month')
                for k in ['s','f']:
                    res[(m,k)]=u[k+'_'+family]-u['p_'+family]
            data[group+'_'+family]=res
    iv,st,years=families(data)
    save(iv,'predictive_bands.csv');save(st,'predictive_stability.csv');save(years,'predictive_years.csv')
    print(pd.DataFrame(coverage).to_string(index=False))
    print(pd.DataFrame(scores).query("group in ('all','alert')")[['m','group','n','none','one','both','all_gain','p_brier','s_brier','f_brier']].round(5).to_string(index=False))
if __name__=='__main__':local()
