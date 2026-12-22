"""EQ07 · differenze appaiate e sensibilità sul calendario effettivo."""
from strategie import *
def run():
    nav=np.load(tmp/'simulazioni.npz')['nav']
    w=np.load(tmp/'target.npz')['weights'].sum(axis=-1)
    logs=np.diff(np.log(nav[...,m]),axis=-1)
    N=logs.shape[-1]
    idx=((np.random.default_rng(20261222).integers(0,N,(10000,(N+2)//3,1))+np.arange(3))%N).reshape(10000,-1)[:,:N]
    stats=pd.read_csv(out/'campioni.csv')
    eq=pd.read_csv('eq06/campioni.csv').query("model=='EQ02'")
    criteria=[];diffs=[];effect=[]
    for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
        s=stats[stats.scenario==sc].set_index(['model','rep'])
        e=eq[eq.scenario==sc].set_index('rep')
        b=s.loc['D3']
        boot=np.exp(logs[:,j,0][:,idx].sum(axis=-1)/years)
        for i,tag in enumerate(models):
            a=s.loc[tag]
            all4=(a.cagr>.5)&(a.dd<.40)&(a.sharpe>e.sharpe)&(a.sortino>e.sortino)
            dominates=(a.cagr>b.cagr)&(a.dd<b.dd)&(a.sharpe>b.sharpe)&(a.sortino>b.sortino)
            different=np.abs(w[i,0]-w[0,0])>1e-10
            criteria.append(dict(model=tag,scenario=sc,eq06=all4.loc[0],pass20=all4.iloc[1:].sum(),dominates=dominates.loc[0],
                         dominates20=dominates.iloc[1:].sum(),cuts=(w[i,0]<1-1e-10).sum(),changes=different.sum(),
                         **{'med_'+k:a[k].iloc[1:].median() for k in ['cagr','dd','sharpe','sortino','y26']}))
            if not i:continue
            logratio=logs[i,j,0]-logs[0,j,0]
            omitted=np.expm1(logratio.sum()-logratio)
            low6,lo,hi,high6=np.quantile(boot[i]-boot[0],[.025/6,.025,.975,1-.025/6])
            d=dict(model=tag,scenario=sc,low=lo,high=hi,low6=low6,high6=high6,loo_min=omitted.min(),loo_max=omitted.max(),
                   loo_wins=(omitted>1e-10).sum(),best=dates[m[logratio.argmax()]].strftime('%Y-%m'),
                   worst=dates[m[logratio.argmin()]].strftime('%Y-%m'))
            for k in ['cagr','dd','sharpe','sortino','y26']:
                dv=a[k]-b[k]
                d['delta_'+k]=dv.loc[0]
                d['med_'+k]=dv.iloc[1:].median()
                d['wins_'+k]=(((-1 if k=='dd' else 1)*dv.iloc[1:])>1e-10).sum()
            # Da prima apertura a prima apertura e, separatamente, fra gli ordini effettivi.
            days=np.r_[plans+delay,m[-1]]
            r=nav[i,j,0,days[1:]]/nav[i,j,0,days[:-1]]-1
            r0=nav[0,j,0,days[1:]]/nav[0,j,0,days[:-1]]-1
            d['helps']=((r-r0>1e-10)&different).sum()
            for h in range(N):
                effect.append(dict(model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),changed=different[h],
                                  order=dates[days[h]],end=dates[days[h+1]],exposure=w[i,0,h],d3_exposure=w[0,0,h],
                                  net=r[h],d3_net=r0[h],delta=r[h]-r0[h],relative_omit_month=omitted[h]))
            diffs.append(d)
    save(criteria,'criteri');save(diffs,'differenze');save(effect,'effetti')
    for s in [criteria,diffs]:print(pd.DataFrame(s).query("scenario=='base'").round(4).to_string(index=False))
if __name__=='__main__':run()
