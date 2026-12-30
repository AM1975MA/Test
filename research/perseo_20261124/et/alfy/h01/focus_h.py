"""Post hoc. Reselect using unchanged G2 forecasts after removing one or two ISINs."""
from shared_h import *
ISINS=['IE00BMDKNW35','IE00BGBN6P67']
def focus():
    ref=pd.read_parquet(P/'paired.parquet')
    attr=pd.read_parquet(P/'attribution.parquet')
    names=pd.read_csv(P/'name_effects.csv')
    tr=names[(names.market=='TR')&(names['view']=='RESEARCH')&(names.H==21)]
    assert tr.nlargest(2,'per_date').asset.tolist()==ISINS
    trials=[]; slots=[]
    for m in ['TR','EU']:
        for adv in LEVELS:
            a=pd.read_parquet(G/'private'/str(adv)/(m+'_validation.parquet'))
            a.asset=a.asset.astype(str)
            for i in [0,1,2]:
                d=a[~a.asset.isin(ISINS[:i])].copy()
                k=d.groupby(I).mix_resid.rank(ascending=False,method='first')<=10
                u=d[k].copy()
                assert u.groupby(I).size().eq(10).all()
                u['costed']=u.fwd*1e4-u.spread_bps-20
                u['gross']=u.fwd*1e4
                u['exclude']=i;u['adv']=adv;u['market']=m
                slots.append(u)
    z=pd.concat(slots,ignore_index=True)
    z.to_parquet(P/'focus_candidates.parquet',index=False)
    k=z[z.used].groupby(KEY+['sid','exclude','adv']).agg(obs=('gross','count'),g=('gross','mean'),c=('costed','mean'),n=('costed','count'))
    for test in ['all10','ohlc8']:
        v=k[k.obs.eq(10)&(k.n.ge(8) if test=='ohlc8' else True)]
        p=v['c' if test=='ohlc8' else 'g'].unstack('adv').dropna()
        wide=(p[500000]-p[1000000]).unstack('exclude')
        b=ref[(ref.question=='threshold')&(ref.test==test)&ref.market.isin(['EU','TR'])].set_index(KEY+['sid']).delta
        pd.testing.assert_series_equal(wide[0].dropna().sort_index(),b.sort_index(),check_names=False,atol=1.e-9)
        for i in [1,2]:
            u=wide[[0,i]].dropna().copy()
            if test=='ohlc8':
                cut=attr[attr.asset.isin(ISINS[:i])].groupby(KEY+['sid']).contrib.sum()
                u['zero']=u[0]-cut.reindex(u.index,fill_value=0)
            else:u['zero']=np.nan
            for key,sub in u.groupby(level=KEY):
                trials.append(dict(**dict(zip(KEY,key)),test=test,excluded=i,n=len(sub),original=sub[0].mean(),zeroed=sub.zero.mean(),
                               reranked=sub[i].mean(),change=(sub[i]-sub[0]).mean(),median=sub[i].median(),
                               wins=(sub[i]>0).mean(),changed_dates=int(((sub[i]-sub[0]).abs()>1.e-9).sum())))
    pd.DataFrame(trials).to_csv(R/'focus.csv',index=False)
    # Check issuer identity against the contemporaneous EUR rows; no use in signal construction.
    x=pd.read_parquet(G/'private/db.parquet')
    x=x[x.key.isin(ISINS)&x.currency.eq('EUR')]
    x[['period_end','key','ticker','name','currency','income']].to_csv(P/'identities.csv',index=False)
if __name__=='__main__':
    control()
    focus()
