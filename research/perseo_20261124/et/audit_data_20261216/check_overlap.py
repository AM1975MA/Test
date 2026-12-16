"""AD01E. Reconcile preliminary counts by fund and by origin for ET61."""
from audit import ET, save, get, pd
def main():
    cat,names,dates=[pd.read_csv(ET/'et59/out'/(s+'.csv')) for s in ['catalog','matched_etfs','origins']]
    assert len(cat)==191 and cat.symbol.is_unique and cat['isin'].notna().all()
    ext=get('extensions')
    assert set(zip(ext.symbol,ext['isin']))==set(zip(cat[cat.added].symbol,cat[cat.added]['isin']))
    assert not dates.duplicated(['eu','date']).any() and (dates.date<dates.maturity).all()
    assert not names.duplicated(['eu','isin','ticker']).any()
    rows=[]
    for n,g in dates.groupby('eu'):
        u=cat if n==191 else cat[~cat.added]
        q=names[names.eu==n]
        assert len(u)==n
        assert set(zip(q.ticker,q['isin'])).issubset(set(zip(u[u.in_TR].symbol,u[u.in_TR]['isin'])))
        assert (g.matched<=g.n_tr).all() and (g.same_y<=g.matched).all()
        assert (g.matched.sum(),g.same_y.sum(),g.same_features.sum())==(q.n.sum(),q.equal_y.sum(),q.equal_x.sum())
        rows.append(dict(catalog=n,shared_isins=u.loc[u.in_TR,'isin'].nunique(),with_pairs=q['isin'].nunique(),
                     origins=len(g),first=g.date.min(),last=g.date.max(),n_tr=g.n_tr.sum(),matched=g.matched.sum(),
                     pct_tr=100*g.matched.sum()/g.n_tr.sum(),equal_returns=g.same_y.sum(),
                     pct_equal=100*g.same_y.sum()/g.matched.sum(),equal_features=g.same_features.sum(),
                     removed=g.removed.sum()))
    print(save(rows,'overlap').round(3).to_string(index=False))
if __name__=='__main__':main()
