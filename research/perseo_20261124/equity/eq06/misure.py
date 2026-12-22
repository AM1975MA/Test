"""EQ06. Confronti appaiati. I controlli statici non sono strategie negoziabili ex ante."""
from segnali import *
def run():
    nav=np.load(tmp/'simulazioni.npz')['nav']
    data=np.load(tmp/'target.npz')
    picks,W=data['pairs'],data['weights']
    logs=np.diff(np.log(nav[...,m]),axis=-1)
    N=logs.shape[-1]
    idx=((np.random.default_rng(20261222).integers(0,N,(10000,(N+2)//3,1))+np.arange(3))%N).reshape(10000,-1)[:,:N]
    stats=pd.read_csv(out/'campioni.csv')
    D=[];C=[];F=[]
    for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
        s=stats[stats.scenario==sc].set_index(['model','rep'])
        refs=s.loc[(slice(None),0),:].loc[models[:4]]
        boot=np.exp(logs[:,j,0][:,idx].sum(axis=-1)/years)
        for i,tag in enumerate(models):
            a=s.loc[tag]
            z=a.loc[0]
            tests=pd.DataFrame(dict(cagr50=a.cagr>.5,dd40=a.dd<.40,sharpe_ok=a.sharpe>s.loc['EQ02'].sharpe,
                                  sortino_ok=a.sortino>s.loc['EQ02'].sortino))
            best=dict(cagr_top=z.cagr>refs.cagr.max(),dd_top=z.dd<refs.dd.min(),sharpe_top=z.sharpe>refs.sharpe.max(),
                      sortino_top=z.sortino>refs.sortino.max())
            C.append(dict(model=tag,scenario=sc,**tests.loc[0].to_dict(),passed=tests.loc[0].all(),**best,beats_all=all(best.values()),
                          pass20=tests.iloc[1:].all(axis=1).sum(),**{'med_'+k:a[k].iloc[1:].median() for k in ['cagr','dd','sharpe','sortino','y26']}))
            if i<4:continue
            fixed=np.full((N,2),W[i,0].mean())
            f,v,rr,orders=single(picks[0],fixed,bps,delay)
            F.append(dict(model=tag,scenario=sc,exposure=f['exposure'],cuts=(W[i,0].sum(axis=1)<1-1e-10).sum(),
                     **{'static_'+k:f[k] for k in ['cagr','dd','sharpe','sortino','y26','orders']},
                     edge_cagr=z.cagr-f['cagr'],dd_saved=f['dd']-z.dd))
            for h,base in enumerate(models[:4]):
                b=s.loc[base]
                diff=logs[i,j,0]-logs[h,j,0]
                omit=np.expm1(sum(diff)-diff)
                lo,hi=np.quantile(boot[i]-boot[h],[.025,.975])
                r=dict(model=tag,scenario=sc,ref=base,low=lo,high=hi,loo_min=omit.min(),loo_max=omit.max(),loo_wins=(omit>0).sum(),
                       best=dates[m[diff.argmax()]].strftime('%Y-%m'),worst=dates[m[diff.argmin()]].strftime('%Y-%m'))
                for k in ['cagr','dd','sharpe','sortino','y26']:
                    d=a[k]-b[k]
                    r['delta_'+k]=d.loc[0]
                    r['med_'+k]=d.iloc[1:].median()
                    r['wins_'+k]=(((-1 if k=='dd' else 1)*d.iloc[1:])>1e-10).sum()
                D.append(r)
    save(C,'criteri');save(D,'differenze');save(F,'liquidita')
    print(pd.DataFrame(C).query("scenario=='base'").round(4).to_string(index=False))
    print(pd.DataFrame(D).query("scenario=='base' & model=='D3'").round(4).to_string(index=False))
    print(pd.DataFrame(F).query("scenario=='base'").round(4).to_string(index=False))
if __name__=='__main__':run()
