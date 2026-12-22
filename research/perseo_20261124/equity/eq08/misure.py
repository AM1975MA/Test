from regole import *
areas=['AZ','TR','EU','USA']
def run():
    units=[];audit=[];effects=[]
    years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2024-01-02')).days/365.2425
    idx=((np.random.default_rng(20261222).integers(0,34,(10000,12,1))+np.arange(3))%34).reshape(10000,-1)[:,:34]
    for area in areas:
        stats=pd.read_csv(out/('conti_'+area+'.csv'))
        data=np.load(tmp/(area+'_eseguiti.npz'))
        z=np.load(tmp/(area+'_piani.npz'))
        w,p,nav=z['weights'],z['picks'],data['nav']
        R=nav.shape[2]
        changed=((np.abs(w-w[:1])>1e-10)|(p!=p[:1])).any(axis=-1)
        assert np.allclose((nav[:,:,:,-1].flatten()/10000)**(1/years)-1,stats.cagr,rtol=0,atol=1e-10)
        time=pd.read_csv(out/('date_'+area+'.csv'))
        assert (time.known<time.plan).all() and (time.last_rank<time.plan).all()
        audit.append(dict(area=area,replicas=R-1,plans=len(time),weeks=time.weeks.sum(),accounts=len(stats),orders=stats.orders.sum(),
                   max_error=stats.error.max(),deferred=stats.wait.sum(),missed=stats.missed.sum(),
                   neutral_pair=int(time.missing_in_pairs.sum()) if area!='AZ' else 0))
        for j,sc in enumerate(scenarios):
            s=stats[stats.scenario==sc].set_index(['model','rep']);ref=s.loc['D3']
            logs=np.diff(np.log(nav[:,j,0]),axis=-1)
            boot=np.exp(logs[:,idx].sum(-1)/years)
            for i,tag in enumerate(models):
                a=s.loc[tag]
                row=dict(area=area,scenario=sc,model=tag,n=R-1,changes=changed[i,0].sum(),
                    median_changes=np.median(changed[i,1:].sum(-1)),orders=a.orders.iloc[0],cost=a.cost.iloc[0],exposure=a.exposure.iloc[0],
                    wait=a.wait.iloc[0],final=a.final.iloc[0])
                for f in ['cagr','dd','sharpe','sortino','y26']:
                    b=a[f].iloc[1:]
                    diff=b-ref[f].iloc[1:]
                    row.update({f:a[f].loc[0],'med_'+f:b.median(),'delta_'+f:diff.median(),
                                  'wins_'+f:(((-1 if f=='dd' else 1)*diff)>1e-10).sum(),
                                  'ties_'+f:(abs(diff)<=1e-10).sum()})
                row['low'],row['high']=np.quantile(boot[i]-boot[0],[.005,.995])
                diff=logs[i]-logs[0]
                row['best']=time.plan.iloc[diff.argmax()][:7]
                row['worst']=time.plan.iloc[diff.argmin()][:7]
                row['loo_wins']=(diff.sum()-diff>1e-10).sum()
                units.append(row)
    u=pd.DataFrame(units)
    for (area,tag),g in u.groupby(['area','model']):
        a=g[g.scenario=='base'].iloc[0]
        ref=u[(u.area==area)&(u.scenario=='base')&(u.model=='D3')].iloc[0]
        ok=(tag in 'ABCDE') and (a.med_cagr>ref.med_cagr) and a.wins_cagr>a.n/2 and a.med_dd<=ref.med_dd+.01 and (g.delta_cagr>0).all()
        u.loc[g.index,'pass_all']=bool(ok)
    save(u,'sintesi');save(audit,'audit')
    print(pd.DataFrame(audit).to_string(index=False))
    print(u.query("scenario=='base'")[['area','model','cagr','dd','sharpe','sortino','med_cagr','med_dd','delta_cagr','wins_cagr','wins_dd','changes','low','high','pass_all']].round(4).to_string(index=False))
if __name__=='__main__':run()
