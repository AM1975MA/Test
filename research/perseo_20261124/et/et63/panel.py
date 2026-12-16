"""ET63. Reconcile AD01C. Draw new challengers using information up to each formation."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib,zipfile,io,gzip
H=Path(__file__).resolve().parent
P=H.parent
O=H/'out';T=H/'tables'
for d in (O,T):d.mkdir(exist_ok=True)
MARKETS=['USA','EU','TR'];SEED=631216;N=1000
MONTHS=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def save(x,k):
    pd.DataFrame(x).to_csv(O/(k+'.csv'),index=False,float_format='%.13g')
def compact(x,k):
    v=gzip.compress(x.to_csv(index=False,float_format='%.12g').encode(),compresslevel=5,mtime=0)
    if len(v)>790000:
        h=len(x)//2
        compact(x.iloc[:h],k+'_a');compact(x.iloc[h:],k+'_b')
    else:(T/(k+'.csv.gz')).write_bytes(v)
def reference():
    key=['market','date','ticker']
    r=pd.concat([pd.read_csv(x,parse_dates=['date','known','native_end']) for x in sorted((P/'et55/tables').glob('rank_159*.csv.gz'))],ignore_index=True)
    assert not r.duplicated(key).any() and r.known.lt(r.date).all() and len(r)==75476
    f=pd.read_csv(P/'et55/out/forecasts.csv',parse_dates=['date','end']).query('group=="BASE" and model=="LKX"')
    assert len(f)==174 and f.date.lt(f.end).all() and not f.duplicated(['market','month']).any()
    digest,fn=next(s.split() for s in (P/'et55/inputs.sha256').read_text().splitlines() if 'ET20_' in s)
    assert hashlib.file_digest((P/fn).open('rb'),'sha256').hexdigest()==digest
    data={};summary=[];sets=[]
    with zipfile.ZipFile(P/fn) as archive:
        for m in MARKETS:
            with np.load(io.BytesIO(archive.read('et20/dati/'+m+'.npz')),allow_pickle=False) as t:
                idx=pd.DatetimeIndex(t['dates']);names=t['names']
                op=pd.DataFrame(t['open'],index=idx,columns=names)
                cl=pd.DataFrame(t['close'],index=idx,columns=names)
            assert idx.is_unique and idx.is_monotonic_increasing
            for z in f.loc[f.market.eq(m)].sort_values('month').itertuples():
                g=r[(r.market==m)&(r.date==z.date)].sort_values('ticker')
                roster=pd.Index(g.ticker);held=pd.Index([z.fav,z.other])
                dt=z.date;end=z.end
                assert z.fav!=z.other and dt.to_period('M').strftime('%Y-%m')==z.month
                a=op.loc[dt].where(lambda p:p>0)
                b=op.loc[end].where(lambda p:p>0)
                ret=b/a-1
                y=ret.reindex(roster);q=ret.reindex(held)
                good=(y.count()>=10 and q.notna().all())
                native=bool(len(g) and g.native_end.eq(end).all())
                both=held.isin(roster).all()
                nz=g.set_index('ticker').native_logret.dropna()
                native_quotes=bool(len(nz)>=10 and held.isin(nz.index).all())
                k=idx.get_loc(dt)
                meta=dict(market=m,month=z.month,date=dt,end=end,cutoff=idx[k-1],roster=len(roster),observed=y.count(),paired=int(q.count()),both=both,native=native,valid=good,strict=good and both and native,legacy=good and both and native and native_quotes,fav=z.fav,other=z.other)
                if not good:
                    summary.append(meta);continue
                assert g.known.eq(idx[k-1]).all() and idx[k-1]<dt
                # These 64 closes and the membership above are the only inputs used to select controls.
                universe=roster.union(held)
                hist=cl.iloc[k-64:k].loc[:,universe].where(lambda v:v>0)
                move=np.log(hist).diff()
                vol=move.std(ddof=1);mom=hist.iloc[-1]/hist.iloc[0]-1
                x=pd.DataFrame({'vol':vol,'mom':mom}).where(move.count()>=50,axis=0).dropna()
                dist=x.rank(pct=True)
                elig=x.index.intersection(roster).sort_values()
                near=[[],[]];mom_names=[]
                if len(elig)>=10:
                    mom_names=x.loc[elig].sort_values('mom',ascending=False,kind='stable').index[:2].tolist()
                    if held.isin(x.index).all():
                        for j,h in enumerate(held):
                            d=((dist.loc[elig]-dist.loc[h])**2).sum(axis=1)
                            near[j]=d.sort_values(kind='stable').index[:10].tolist()
                pairs=[(i,j) for i in near[0] for j in near[1] if i!=j]
                meta.update(n_features=len(elig),fav_ret=q.iloc[0],other_ret=q.iloc[1],pair=q.mean(),basket=y.mean(),edge=q.mean()-y.mean(),gap=q.iloc[0]-q.iloc[1],momentum='|'.join(mom_names),n_pairs=len(pairs))
                data[m,z.month]=(y,ret,q,pairs,mom_names)
                summary.append(meta)
                sets.append(dict(market=m,month=z.month,fav=z.fav,other=z.other,near_fav='|'.join(near[0]),near_other='|'.join(near[1]),momentum='|'.join(mom_names)))
    check=pd.DataFrame(summary)
    for col in ['valid','strict','legacy']:
        common=check.groupby('month')[col].all()
        check['all_'+col]=check.month.map(common)
    assert check.groupby('market').valid.sum().reindex(MARKETS).tolist()==[58,51,56]
    main=check[check.all_valid].groupby('market').mean(numeric_only=True).loc[MARKETS]
    assert check.all_valid.sum()==153 and check.all_legacy.sum()==84
    np.testing.assert_allclose(100*main.edge,[2.48,1.64,1.96],rtol=0,atol=.01)
    np.testing.assert_allclose(100*main.gap,[2.40,.83,-.88],rtol=0,atol=.01)
    print('AD01C verified',len(check),'common',int(check.all_valid.sum()/3),'strict',int(check.all_strict.sum()/3))
    save(check,'coverage');save(sets,'controls')
    return data,check
if __name__=='__main__':reference()
