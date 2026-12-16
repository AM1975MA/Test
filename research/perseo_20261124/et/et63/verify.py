"""ET63B. Reconcile choices, enumerate pairs and replay the recorded random indices."""
from panel import *
def read(k):return pd.concat([pd.read_csv(x) for x in sorted(T.glob(k+'*.csv.gz'))],ignore_index=True)
def main():
    key=['market','date']
    check=pd.read_csv(O/'coverage.csv')
    digest,fn=next(s.split() for s in (P/'et55/inputs.sha256').read_text().splitlines() if 'ET12_' in s)
    assert hashlib.file_digest((P/fn).open('rb'),'sha256').hexdigest()==digest
    with zipfile.ZipFile(P/fn) as s:plans=pd.read_csv(s.open('et12/dati/piani.csv'))
    z=check.merge(plans,on=key,validate='one_to_one')
    assert len(z)==174 and z.known.lt(z.date).all()
    assert (np.where(z.weight_a>.5,z.a,z.b)==z.fav).all() and (np.where(z.weight_a>.5,z.b,z.a)==z.other).all()
    print('174 exact pairs, dates and favorites from the ET12 archive')
    data,d=reference()
    paths=read('paths');draw=read('draws').groupby(['market','month','test'])
    monthly=pd.read_csv(O/'monthly.csv').set_index(['market','month','test'])
    out=[];audit=[];more=[]
    for m in MARKETS:
        by={k:[] for k in monthly.index.get_level_values(2).unique()}
        for z in d[d.market.eq(m)&d.all_valid].itertuples():
            mo=z.month
            y,r,q,pairs,top=data[m,mo]
            a=y.dropna().values
            i,j=np.triu_indices(len(a),k=1)
            outcomes=(a[i]+a[j])/2
            pr=((outcomes<q.mean()-1.e-12).sum()+.5*(abs(outcomes-q.mean())<=1.e-12).sum())/len(outcomes)
            assert abs(pr-monthly.loc[(m,mo,'uniform'),'win_fraction'])<1.e-10
            assert abs(outcomes.mean()-z.basket)<1.e-10
            audit.append(dict(market=m,month=mo,n=len(a),combinations=len(outcomes),rank=pr,observed=z.observed,roster=z.roster))
            for k in by:
                target=q.iloc[0] if k=='favorite' else q.mean()
                if k=='momentum':v=np.array([r.loc[top].values.mean() if len(top)==2 else np.nan])
                elif k=='matched' and not pairs:v=np.full(N,np.nan)
                else:
                    g=draw.get_group((m,mo,k)).sort_values('path')
                    assert g.path.tolist()==list(range(1,N+1))
                    left=g.i.values;right=g.j.values
                    if k=='favorite':v=q.values[left]
                    elif k=='matched':
                        u=np.array(pairs)[left];assert (u[:,0]!=u[:,1]).all()
                        v=r.reindex(u.ravel()).values.reshape(N,2).mean(axis=1)
                    else:
                        b=a if k=='uniform' else y.values
                        assert (left!=right).all()
                        v=np.column_stack([b[left],b[right]]).mean(axis=1)
                    assert np.array_equal(np.isfinite(v),g.valid.values)
                by[k].append((mo,target,v))
        for k,history in by.items():
            for sample in ['common','minus2']:
                t=[x for x in history if sample=='common' or x[0] not in ('2023-11','2023-12')]
                cur=np.vstack([a[2] for a in t]);diff=np.array([a[1] for a in t])[:,None]-cur
                e=np.nanmean(diff,axis=0);n=np.isfinite(cur).sum(0)
                if sample=='common':
                    prev=paths[(paths['sample']=='common')&(paths.market==m)&(paths.test==k)].sort_values('path')
                    np.testing.assert_allclose(e,prev.edge,atol=1.e-10,rtol=0.)
                    np.testing.assert_array_equal(n,prev.months)
                else:
                    mask=monthly.loc[m].xs(k,level='test').drop(['2023-11','2023-12'])
                    out.append(dict(market=m,test=k,dates=len(t),mean_available=mask.excess.count(),usable_min=n.min(),usable_max=n.max(),n_paths=len(e),at_least=(e<=1.e-12).sum(),mean_excess=mask.excess.mean(),win_fraction=mask.win_fraction.mean()))
                    more.append(pd.DataFrame(dict(market=m,test=k,path=np.arange(1,len(n)+1),months=n,edge=e)))
    save(audit,'enumeration');save(out,'minus2');compact(pd.concat(more),'minus2_paths')
    print('153 direct enumerations and 12,003 common-window sequences verified')
if __name__=='__main__':main()
