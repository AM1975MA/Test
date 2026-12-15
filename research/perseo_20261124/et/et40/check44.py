from books import *
def controls():
    e=read40('examples')
    ok=e.groupby(['month','market'])[['skip','stale']].max().sum(axis=1).eq(0)
    f=frame()
    take=pd.MultiIndex.from_frame(f[['month','market']]).isin(ok[ok].index)
    clean=f[(f.alt=='real')|take]
    duplicate=f[f.alt=='real'].copy();duplicate=pd.concat([duplicate,duplicate.assign(alt='L')],ignore_index=True)
    ref=read40('forecasts').query('not remove').set_index(['rule','month','market']).sort_index()
    checks=[];preds=[]
    for i in range(24,82):
        _,vv,_=apply_rule(duplicate,'L',i)
        prev=ref.loc[('C',MONTH[i]),:].sort_index()
        err=np.max(abs(vv[:,0]-prev.w.values));assert err<1e-10
        checks.append(dict(month=MONTH[i],max_duplicate_error=err))
        for r in ['L','S']:
            # Past alternative outcomes are missing only for the affected market-month.
            obs,v,info=apply_rule(clean,r,i)
            for x,row in zip(obs.itertuples(),v):
                w=row[0]
                preds.append(dict(market=x.market,rule=r,month=x.month,w=w,loss=max(0,x.D)**2*(1-2*w)**2+min(0,x.D)**2*(2*w)**2,n=info['n']))
    write40(checks,'duplicate')
    rows=[]
    for (m,r),df in pd.DataFrame(preds).groupby(['market','rule']):
        w=np.r_[np.full(24,np.nan),df.w.values]
        c=load(m);x=simulate(c,target(c,w),c.dist)
        n=ok[ok].reset_index().market.eq(m).sum()
        rows.append(dict(market=m,rule=r,pairs_ok=n,avg_loss=df.loss.mean(),**stats(x)))
    write40(rows,'clean')
    print(read40('clean')[['market','rule','pairs_ok','avg_loss','cagr','mdd']])
if __name__=='__main__':controls()
