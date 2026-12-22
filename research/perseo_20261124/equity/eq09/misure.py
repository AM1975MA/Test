"""EQ09. Tutte le differenze sono variante meno controllo, calo in valore assoluto."""
from simula import *
def run():
    units=[];comparisons=[]
    years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2024-01-02')).days/365.2425
    idx=((np.random.default_rng(20261222).integers(0,34,(10000,12,1))+np.arange(3))%34).reshape(10000,-1)[:,:34]
    eq08=pd.read_csv(out/'conti_AZB.csv')
    for area in areas:
        stats=pd.read_csv(out/('conti_'+area+'.csv'))
        data=np.load(tmp/(area+'.npz'))
        nav,w=data['nav'],data['weights']
        R=nav.shape[2]
        cuts=w.sum(-1)<1-1e-10
        assert np.allclose((nav[:,:,:,-1].flatten()/10000)**(1/years)-1,stats.cagr,rtol=0,atol=1e-10)
        time=pd.read_csv(out/('piani_'+area+'.csv'))
        for j,sc in enumerate(scenarios):
            s=stats[stats.scenario==sc].set_index(['model','rep']);ref=s.loc['MAX']
            logs=np.diff(np.log(nav[:,j,0]),axis=-1)
            boot=np.exp(logs[:,idx].sum(-1)/years)
            for i,tag in enumerate(models):
                a=s.loc[tag]
                row=dict(area=area,scenario=sc,model=tag,n=R-1,cuts=cuts[i,0].sum(),median_cuts=np.median(cuts[i,1:].sum(-1)),
                         orders=a.orders.iloc[0],cost=a.cost.iloc[0],exposure=a.exposure.iloc[0],wait=a.wait.iloc[0],final=a.final.iloc[0])
                targets={k:s.loc[k] for k in ['MAX','ZERO','B']}
                if area in ('AZ','AZB'):targets['EQ08B']=eq08[(eq08.scenario==sc)&(eq08.model=='MAX')].set_index('rep')
                for k,base in targets.items():
                    alt=dict(area=area,model=tag,scenario=sc,ref=k,n=R-1)
                    for f in ['cagr','dd','sharpe','sortino','y26']:
                        b=a[f].iloc[1:]
                        diff=b-base[f].iloc[1:]
                        d={'delta_'+f:diff.median(),'wins_'+f:(((-1 if f=='dd' else 1)*diff)>1e-10).sum(),
                           'ties_'+f:(abs(diff)<=1e-10).sum()}
                        alt.update({'full_'+f:a[f].loc[0]-base[f].loc[0],**d})
                        if k=='MAX':
                            row.update({f:a[f].loc[0],'med_'+f:b.median(),**d})
                    comparisons.append(alt)
                if i>=2:row['low'],row['high']=np.quantile(boot[i]-boot[0],[.025/6,1-.025/6])
                diff=logs[i]-logs[0]
                omit=np.expm1(diff.sum()-diff)
                row.update(loo_wins=(omit>1e-10).sum(),loo_worst=omit.min(),best=time.plan.iloc[diff.argmax()][:7],
                           worst=time.plan.iloc[diff.argmin()][:7])
                units.append(row)
    u=pd.DataFrame(units)
    for (area,tag),g in u.groupby(['area','model']):
        a=g[g.scenario=='base'].iloc[0]
        ref=u[(u.area==area)&(u.scenario=='base')&(u.model=='MAX')].iloc[0]
        ok=(tag in models[2:]) and (a.med_cagr>ref.med_cagr) and a.wins_cagr>a.n/2 and a.med_dd<=ref.med_dd+.01 and (g.delta_cagr>0).all()
        u.loc[g.index,'pass_all']=bool(ok)
    save(u,'sintesi');save(comparisons,'confronti')
    print(u.query("scenario=='base'")[['area','model','cagr','dd','sharpe','sortino','med_cagr','med_dd','delta_cagr','wins_cagr','wins_dd','cuts','low','high','pass_all']].round(4).to_string(index=False))
if __name__=='__main__':run()
