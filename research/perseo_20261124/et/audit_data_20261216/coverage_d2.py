"""AD01C post-hoc coverage sensitivity. Only derived summaries, no archived quotes."""
from rank import *
from check_fills import checked_zip,manifest
import sys,io
def main(root):
    name='Perseo_ET20_Ricerca.zip'
    r=read('rank_159')
    f=get('forecasts').query('group=="BASE" and model=="LKX"')
    rows=[];summary=[]
    with checked_zip(root/name,manifest('inputs')['inputs/ETF/'+name]) as z:
        for m in MARKETS:
            with np.load(io.BytesIO(z.read('et20/dati/'+m+'.npz')),allow_pickle=False) as t:
                op=pd.DataFrame(t['open'],index=pd.DatetimeIndex(t['dates']),columns=t['names'])
            for rec in f[f.market==m].itertuples():
                members=r.loc[(r.market==m)&(r.date==rec.date),'ticker']
                prices=op.loc[[rec.date,rec.end]].where(lambda x:x>0)
                ret=prices.iloc[1]/prices.iloc[0]-1.
                y=ret.reindex(members).dropna()
                held=ret.reindex([rec.fav,rec.other])
                row=dict(market=m,month=rec.month,n_members=len(members),n=len(y),n_held_observed=held.count(),
                     both_in_set=bool(held.index.isin(members).all()))
                if len(y)>=10 and held.notna().all():
                    row.update(pair_excess_pp=100*(held.mean()-y.mean()),gap_pp=100*(held.iloc[0]-held.iloc[1]))
                rows.append(row)
    u=save(rows,'sensitivity_dates')
    cols=['pair_excess_pp','gap_pp']
    a=u.pivot(index='month',columns='market',values=cols).reindex(M)
    good=a.notna().all(axis=1)
    for mask,sel in [('all',u),('common',u[u.month.isin(M[good])])]:
        for m,t in sel.groupby('market'):
            for col in cols:
                v=t.set_index('month')[col].dropna()
                summary.append(dict(market=m,sample=mask,metric=col,n=len(v),mean=v.mean(),median=v.median(),
                                    early=v[v.index<'2024'].mean(),late=v[v.index>='2024'].mean(),
                                    no3=v.nsmallest(len(v)-3).mean(),wins=(v>0).sum()))
    print(save(summary,'sensitivity').round(3).to_string(index=False))
    assert good.sum()>=24
    y=a[good];t=y.mean().values;dest=[]
    for l in [3,6,12]:
        idx=blocks(len(M),l);counts=np.zeros_like(idx,dtype=float)
        np.add.at(counts,(np.arange(B)[:,None],idx),1)
        w=counts[:,good.to_numpy()];w=w[w.sum(1)>0]
        b=(w@y.values)/w.sum(1,keepdims=True)
        sd=b.std(0,ddof=1);c=np.quantile((abs(b-t)/sd).max(1),.95)
        for j,(metric,m) in enumerate(y.columns):
            dest.append(dict(market=m,metric=metric,block=l,n=len(y),mean=t[j],low=t[j]-c*sd[j],high=t[j]+c*sd[j]))
    save(dest,'sensitivity_bands')
if __name__=='__main__':main(Path(sys.argv[1]))
